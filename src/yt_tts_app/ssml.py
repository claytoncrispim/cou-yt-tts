"""SSML preprocessing and narrative enhancement for TTS narration."""

from __future__ import annotations

import re
import xml.etree.ElementTree as ET
from html import escape as html_escape

BASELINE_PROSODY_OPEN = '<prosody rate="88%" pitch="-1st">'
BASELINE_PROSODY_CLOSE = "</prosody>"
REVEAL_PROSODY_OPEN = '<prosody rate="82%" pitch="-2st">'
REVEAL_PROSODY_CLOSE = "</prosody>"


def escape_text_for_ssml(text: str) -> str:
    """Safely escape text for use in SSML.
    
    Escapes reserved XML characters: &, <, >, ", and '
    """
    return html_escape(text, quote=True)


def inject_narrative_beats(text: str) -> str:
    """Add dramatic pacing with SSML break tags and prosody elements.
    
    - Inserts 1100ms breaks at paragraph boundaries (double newlines)
    - Inserts 600ms breaks after ellipses (...) and em-dashes (—)
    - Wraps dramatic reveals with deeper/slower flat prosody transitions
    """
    # Normalize newlines to newline character
    text = text.replace('\r\n', '\n')
    
    # Insert 1100ms break at explicit beat markers.
    text = re.sub(r'\[BEAT\]', '\n<break time="1100ms"/>\n', text)

    # Insert 1100ms break at paragraph boundaries (double newlines).
    text = re.sub(r'\n\s*\n+', '\n<break time="1100ms"/>\n', text, flags=re.MULTILINE)
    
    # Insert 600ms break after ellipses (preserve ellipses, add break after them)
    text = re.sub(r'(\.\.\.)(\s+)', r'\1<break time="600ms"/>\2', text)
    
    # Insert 600ms break after em-dashes
    text = re.sub(r'(—)(\s+)', r'\1<break time="600ms"/>\2', text)
    
    # Handle [REVEAL] markers with flat (non-nested) prosody transitions.
    text = re.sub(
        r'\[REVEAL\](.*?)\[/REVEAL\]',
        (
            BASELINE_PROSODY_CLOSE
            + REVEAL_PROSODY_OPEN
            + r"\1"
            + REVEAL_PROSODY_CLOSE
            + BASELINE_PROSODY_OPEN
        ),
        text,
        flags=re.DOTALL
    )
    
    return text


def preprocess_text_for_ssml(text: str, enable_prosody: bool = True) -> str:
    """Preprocess raw text for SSML narration.
    
    Args:
        text: Raw script text
        enable_prosody: If True, inject narrative beats and prosody markers
        
    Returns:
        SSML-safe text with optional prosody enhancements
    
    IMPORTANT: Escapes only content text, NOT SSML markup tags.
    When enable_prosody=True, inject narrative beats FIRST (before escaping),
    then escape only the non-markup text.
    """
    if not enable_prosody:
        # Simple case: just escape the text
        return escape_text_for_ssml(text)
    
    # For prosody mode, we need to:
    # 1. Inject narrative beats (adds SSML markup)
    # 2. Escape only the content, not the markup we just added
    
    # First, inject narrative beats (this adds SSML tags)
    text = inject_narrative_beats(text)
    
    # Now escape text content, but protect SSML tags from escaping
    # Split by SSML tags, escape non-tag content, then recombine
    text = _escape_content_preserve_ssml(text)

    # Apply solemn baseline prosody around the full chunk text.
    text = f"{BASELINE_PROSODY_OPEN}{text}{BASELINE_PROSODY_CLOSE}"
    text = strip_empty_prosody_pairs(text)
    
    return text


def _escape_content_preserve_ssml(text: str) -> str:
    """Escape XML-reserved characters in content while preserving SSML tags.
    
    Uses regex to identify SSML tags and only escapes the text between them.
    """
    # Pattern: match SSML tags (any < ... > that looks like a tag)
    # and preserve them while escaping everything else
    
    result = []
    last_end = 0
    
    # Find all SSML tags: <something> or </something>
    for match in re.finditer(r'</?[a-z]+[^>]*>', text, re.IGNORECASE):
        # Escape text before this tag
        content_before = text[last_end:match.start()]
        result.append(html_escape(content_before, quote=True))
        
        # Keep the tag as-is (don't escape it)
        result.append(match.group(0))
        
        last_end = match.end()
    
    # Escape any remaining text after the last tag
    remaining = text[last_end:]
    result.append(html_escape(remaining, quote=True))
    
    return ''.join(result)


def strip_empty_prosody_pairs(text: str) -> str:
    """Strip empty prosody segments created by reveal transitions at boundaries."""
    return re.sub(r'<prosody\b[^>]*>\s*</prosody>', '', text, flags=re.IGNORECASE)


def wrap_in_speak_tags(text: str) -> str:
    """Wrap text in <speak> tags if not already wrapped.
    
    If text already has </speak> at the end (from _fix_cross_boundary_prosody),
    just ensure it starts with <speak>.
    """
    text = strip_empty_prosody_pairs(text.strip())
    
    # If already properly wrapped, return as-is
    if text.startswith('<speak>') and text.endswith('</speak>'):
        return text
    
    # If it ends with </speak> but doesn't start with <speak>, just add start
    if text.endswith('</speak>') and not text.startswith('<speak>'):
        return f'<speak>{text}'
    
    # If it starts with <speak> but doesn't end with </speak>, just add end
    if text.startswith('<speak>') and not text.endswith('</speak>'):
        return f'{text}</speak>'
    
    # Otherwise, wrap both sides
    return f'<speak>{text}</speak>'


def is_valid_ssml_chunk(chunk: str) -> bool:
    """Validate chunk XML and reject nested prosody blocks."""
    try:
        root = ET.fromstring(chunk)
    except ET.ParseError:
        return False

    if root.tag != "speak":
        return False

    return not _has_nested_prosody(root)


def _has_nested_prosody(element: ET.Element, inside_prosody: bool = False) -> bool:
    current_is_prosody = element.tag == "prosody"
    if current_is_prosody and inside_prosody:
        return True

    next_inside = inside_prosody or current_is_prosody
    for child in list(element):
        if _has_nested_prosody(child, next_inside):
            return True
    return False
