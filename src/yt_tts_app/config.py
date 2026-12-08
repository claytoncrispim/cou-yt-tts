"""Conservative defaults for the internal TTS app."""

DEFAULT_LANGUAGE_CODE = "en-US"
DEFAULT_SAMPLE_RATE_HZ = 24000
# Keep below the 5,000-byte API content limit to leave a small safety margin.
DEFAULT_MAX_INPUT_CHARS = 4500
DEFAULT_OUTPUT_FORMAT = "wav"
DEFAULT_OUTPUT_DIR = "output"
DEFAULT_TONE_PROMPT: str | None = None
DEFAULT_VOICE_NAME = "en-US-Chirp3-HD-Algenib"
DEFAULT_EUR_PER_USD = 0.92
# Default budget estimate for Chirp 3 HD: 30 USD per 1M chars.
DEFAULT_CHIRP3_USD_PER_1M_CHARS = 30.0
