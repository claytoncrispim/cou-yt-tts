"""Helpers for writing audio files."""

from __future__ import annotations

from io import BytesIO
from pathlib import Path
import wave


def wrap_linear16_as_wav(linear16_bytes: bytes, sample_rate_hz: int) -> bytes:
    """Wrap raw LINEAR16 bytes into a WAV container."""
    buffer = BytesIO()
    with wave.open(buffer, "wb") as wav_file:
        wav_file.setnchannels(1)
        wav_file.setsampwidth(2)
        wav_file.setframerate(sample_rate_hz)
        wav_file.writeframes(linear16_bytes)
    return buffer.getvalue()


def write_audio_file(
    *,
    audio_content: bytes,
    output_path: Path,
    output_format: str,
    sample_rate_hz: int,
) -> None:
    output_path.parent.mkdir(parents=True, exist_ok=True)
    data = audio_content
    if output_format == "wav":
        data = wrap_linear16_as_wav(audio_content, sample_rate_hz)
    output_path.write_bytes(data)
