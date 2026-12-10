"""Conservative defaults for the internal TTS app."""

DEFAULT_LANGUAGE_CODE = "en-US"
DEFAULT_SAMPLE_RATE_HZ = 24000
# Keep below the 5,000-byte API content limit to leave a small safety margin.
DEFAULT_MAX_INPUT_CHARS = 4500
DEFAULT_OUTPUT_FORMAT = "wav"
DEFAULT_OUTPUT_DIR = "output"
DEFAULT_TONE_PROMPT: str | None = None
DEFAULT_NARRATION_STYLE_PROMPT = (
    "Role: Veteran investigative historian and late-night dark folklore storyteller "
    "narrating an atmospheric documentary. Tone: Low, calm, grounded, and quietly ominous "
    "- never melodramatic, theatrical, or overly bright. Pacing: Unhurried and deliberate, "
    "with natural breaths and a brief, weighted pause before pivotal facts, dates, and twists. "
    "Vocal Quality: Deep, resonant, slightly subdued chest voice with clean articulation and "
    "minimal rushing at the ends of sentences. Emotional Restraint: Understated and clinical "
    "at first, allowing subtle tension and quiet dread to build naturally rather than shouting "
    "or rushing. Delivery Cues: Treat ellipses (...) as a lingering hesitation, em-dashes (--) "
    "as a sharp pivot or quiet aside, and paragraph breaks as a full breath between scenes. "
    "Avoid: Upbeat inflection, news-anchor energy, rushing through clauses, or exaggerated "
    "horror-movie cliches."
)
DEFAULT_VOICE_NAME = "en-US-Neural2-D"
DEFAULT_EUR_PER_USD = 0.92
# Default budget estimate for Chirp 3 HD: 30 USD per 1M chars.
DEFAULT_CHIRP3_USD_PER_1M_CHARS = 30.0
