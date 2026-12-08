"""CLI entry point for the repository scaffold."""

from __future__ import annotations

import argparse
from pathlib import Path

from .audio import write_audio_file
from .config import (
    DEFAULT_CHIRP3_USD_PER_1M_CHARS,
    DEFAULT_EUR_PER_USD,
    DEFAULT_LANGUAGE_CODE,
    DEFAULT_OUTPUT_DIR,
    DEFAULT_OUTPUT_FORMAT,
    DEFAULT_MAX_INPUT_CHARS,
    DEFAULT_SAMPLE_RATE_HZ,
    DEFAULT_TONE_PROMPT,
    DEFAULT_VOICE_NAME,
)
from .google_tts import TtsRequest, synthesize
from .scripts import SCRIPTS


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(
        prog="yt-tts",
        description="Internal CLI for Cou Google Cloud TTS generation.",
    )
    parser.add_argument(
        "--version",
        action="version",
        version="0.1.0",
    )
    subparsers = parser.add_subparsers(dest="command", required=True)

    list_parser = subparsers.add_parser("list-scripts", help="List built-in narration scripts.")
    list_parser.set_defaults(handler=handle_list_scripts)

    generate_parser = subparsers.add_parser("generate", help="Generate audio from text or script.")
    text_group = generate_parser.add_mutually_exclusive_group(required=True)
    text_group.add_argument("--text", help="Raw text to synthesize.")
    text_group.add_argument("--script", choices=sorted(SCRIPTS), help="Built-in script name.")
    generate_parser.add_argument(
        "--output",
        help=f"Output file path. Default: {DEFAULT_OUTPUT_DIR}/<name>.{DEFAULT_OUTPUT_FORMAT}",
    )
    generate_parser.add_argument(
        "--format",
        choices=["wav", "mp3"],
        default=DEFAULT_OUTPUT_FORMAT,
        help="Output format.",
    )
    generate_parser.add_argument(
        "--language-code",
        default=DEFAULT_LANGUAGE_CODE,
        help="Language code for generated speech.",
    )
    generate_parser.add_argument(
        "--voice-name",
        default=DEFAULT_VOICE_NAME,
        help=f"Google TTS voice name. Default: {DEFAULT_VOICE_NAME}",
    )
    generate_parser.add_argument(
        "--model-name",
        help="Optional Google TTS model name (required for tone prompt with Gemini TTS).",
    )
    generate_parser.add_argument(
        "--tone-prompt",
        default=DEFAULT_TONE_PROMPT,
        help="Optional tone/style instruction sent in input.prompt.",
    )
    generate_parser.add_argument(
        "--sample-rate-hz",
        type=int,
        default=DEFAULT_SAMPLE_RATE_HZ,
        help="Sample rate for generated audio.",
    )
    generate_parser.add_argument(
        "--max-input-chars",
        type=int,
        default=DEFAULT_MAX_INPUT_CHARS,
        help="Per-request character cap; longer text is automatically chunked.",
    )
    generate_parser.add_argument(
        "--dry-run",
        action="store_true",
        help="Print what would be generated without calling Google Cloud.",
    )
    generate_parser.add_argument(
        "--verbose-chunks",
        action="store_true",
        help="Print each chunk preview plus character/byte counts.",
    )
    generate_parser.add_argument(
        "--cost-eur-per-1m-chars",
        type=float,
        help="Optional Euro pricing rate used for chunk cost estimates.",
    )
    generate_parser.add_argument(
        "--cost-usd-per-1m-chars",
        type=float,
        help="Optional USD pricing rate used for chunk cost estimates.",
    )
    generate_parser.add_argument(
        "--eur-per-usd",
        type=float,
        default=DEFAULT_EUR_PER_USD,
        help=f"FX conversion for USD-priced models. Default: {DEFAULT_EUR_PER_USD}",
    )
    generate_parser.add_argument(
        "--overwrite",
        action="store_true",
        help="Allow replacing an existing output file.",
    )
    generate_parser.set_defaults(handler=handle_generate)
    return parser


def handle_list_scripts(_: argparse.Namespace) -> int:
    for name in sorted(SCRIPTS):
        print(name)
    return 0


def _resolve_text(args: argparse.Namespace) -> tuple[str, str]:
    if args.script is not None:
        return SCRIPTS[args.script], args.script
    return args.text, "narration"


def _resolve_output_path(args: argparse.Namespace, stem_name: str) -> Path:
    if args.output:
        return Path(args.output)
    return Path(DEFAULT_OUTPUT_DIR) / f"{stem_name}.{args.format}"


def _find_best_split(text: str, start: int, end: int) -> int:
    # Prefer ending a chunk on sentence punctuation to keep prosody natural.
    for index in range(end - 1, start - 1, -1):
        char = text[index]
        if char not in ".!?":
            continue

        next_index = index + 1
        if next_index >= len(text) or text[next_index].isspace() or text[next_index] in '"\'”’)]':
            return next_index

    # Fall back to whitespace boundaries.
    split = end
    while split > start and not text[split - 1].isspace():
        split -= 1
    if split > start:
        return split

    # Hard split for very long tokens.
    return end


def _chunk_text(text: str, max_chars: int) -> list[str]:
    if max_chars < 1:
        raise ValueError("max-input-chars must be greater than 0.")

    if len(text) <= max_chars:
        return [text]

    chunks: list[str] = []
    start = 0
    while start < len(text):
        end = min(start + max_chars, len(text))
        split = end if end == len(text) else _find_best_split(text, start, end)

        chunk = text[start:split].strip()
        if chunk:
            chunks.append(chunk)

        start = split
        while start < len(text) and text[start].isspace():
            start += 1

    return chunks


def _chunk_preview(text_chunk: str, max_preview_chars: int = 80) -> str:
    normalized = " ".join(text_chunk.split())
    if len(normalized) <= max_preview_chars:
        return normalized
    return normalized[: max_preview_chars - 3].rstrip() + "..."


def _resolve_cost_eur_per_1m_chars(args: argparse.Namespace) -> tuple[float, str]:
    if args.cost_eur_per_1m_chars is not None:
        if args.cost_eur_per_1m_chars < 0:
            raise ValueError("cost-eur-per-1m-chars must be >= 0.")
        return args.cost_eur_per_1m_chars, "provided directly"

    if args.cost_usd_per_1m_chars is not None:
        if args.cost_usd_per_1m_chars < 0:
            raise ValueError("cost-usd-per-1m-chars must be >= 0.")
        if args.eur_per_usd <= 0:
            raise ValueError("eur-per-usd must be greater than 0.")
        return args.cost_usd_per_1m_chars * args.eur_per_usd, "converted from USD rate"

    if args.eur_per_usd <= 0:
        raise ValueError("eur-per-usd must be greater than 0.")
    return DEFAULT_CHIRP3_USD_PER_1M_CHARS * args.eur_per_usd, "default Chirp3 budget rate"


def _print_chunk_details(text_chunks: list[str], args: argparse.Namespace) -> None:
    eur_per_1m_chars, cost_source = _resolve_cost_eur_per_1m_chars(args)
    if args.model_name and "gemini" in args.model_name.lower():
        print(
            "Cost note: Gemini TTS billing is token-based. "
            "Below is a character-based Euro budget estimate only."
        )

    print(f"Chunk audit: {len(text_chunks)} request(s)")
    print(f"Cost rate: EUR {eur_per_1m_chars:.4f} per 1M chars ({cost_source})")
    total_chars = 0
    total_bytes = 0
    total_cost_eur = 0.0
    for index, text_chunk in enumerate(text_chunks, start=1):
        chars = len(text_chunk)
        utf8_bytes = len(text_chunk.encode("utf-8"))
        chunk_cost_eur = (chars / 1_000_000) * eur_per_1m_chars
        preview = _chunk_preview(text_chunk)
        total_chars += chars
        total_bytes += utf8_bytes
        total_cost_eur += chunk_cost_eur
        print(
            f"  chunk {index}: chars={chars}, bytes={utf8_bytes}, "
            f"cost_eur={chunk_cost_eur:.6f}, preview=\"{preview}\""
        )
    print(
        f"Chunk totals: chars={total_chars}, bytes={total_bytes}, "
        f"estimated_cost_eur={total_cost_eur:.6f}"
    )


def handle_generate(args: argparse.Namespace) -> int:
    text, output_stem = _resolve_text(args)
    text_chunks = _chunk_text(text, args.max_input_chars)

    if args.tone_prompt and (not args.model_name or "gemini" not in args.model_name.lower()):
        raise ValueError(
            "Tone prompt is only supported with Gemini TTS models. "
            "Set --model-name to a Gemini model (for example, gemini-3.1-flash-tts-preview)."
        )

    output_path = _resolve_output_path(args, output_stem)

    if args.dry_run:
        tone_suffix = f', tone="{args.tone_prompt}"' if args.tone_prompt else ""
        model_suffix = f", model={args.model_name}" if args.model_name else ""
        voice_suffix = f", voice={args.voice_name}" if args.voice_name else ""
        chunk_suffix = f" in {len(text_chunks)} request(s)" if len(text_chunks) > 1 else ""
        print(
            f"Dry run: would generate {len(text)} chars as {args.format} "
            f"to {output_path} ({args.language_code}, {args.sample_rate_hz} Hz{voice_suffix}{model_suffix}{tone_suffix})"
            f"{chunk_suffix}."
        )
        if args.verbose_chunks:
            _print_chunk_details(text_chunks, args)
        return 0

    # Only check for existing files when actually generating (not in dry-run mode)
    if output_path.exists() and not args.overwrite:
        raise FileExistsError(
            f"Output file already exists: {output_path}. Use --overwrite to replace it."
        )

    if args.verbose_chunks:
        _print_chunk_details(text_chunks, args)

    response_audio_chunks: list[bytes] = []
    for index, text_chunk in enumerate(text_chunks, start=1):
        if len(text_chunks) > 1:
            print(f"Synthesizing chunk {index}/{len(text_chunks)} ({len(text_chunk)} chars)...")
        response_audio_chunks.append(
            synthesize(
                TtsRequest(
                    text=text_chunk,
                    language_code=args.language_code,
                    voice_name=args.voice_name,
                    model_name=args.model_name,
                    sample_rate_hz=args.sample_rate_hz,
                    output_format=args.format,
                    tone_prompt=args.tone_prompt,
                )
            )
        )

    response_audio = b"".join(response_audio_chunks)
    write_audio_file(
        audio_content=response_audio,
        output_path=output_path,
        output_format=args.format,
        sample_rate_hz=args.sample_rate_hz,
    )
    print(f"Generated {output_path}")
    return 0


def main(argv: list[str] | None = None) -> int:
    parser = build_parser()
    args = parser.parse_args(argv)
    return args.handler(args)
