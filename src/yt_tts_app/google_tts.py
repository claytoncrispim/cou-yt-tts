"""Google Cloud Text-to-Speech integration."""

from __future__ import annotations

from dataclasses import dataclass

try:
    from google.cloud import texttospeech
except ImportError:  # pragma: no cover
    texttospeech = None


@dataclass(frozen=True)
class TtsRequest:
    text: str
    language_code: str
    sample_rate_hz: int
    output_format: str
    voice_name: str | None = None
    model_name: str | None = None
    tone_prompt: str | None = None


def _build_synthesis_input(text: str, tone_prompt: str | None):
    input_kwargs = {"text": text}
    if tone_prompt:
        input_kwargs["prompt"] = tone_prompt
    try:
        return texttospeech.SynthesisInput(**input_kwargs)
    except TypeError as exc:
        if tone_prompt:
            raise RuntimeError(
                "Installed google-cloud-texttospeech does not support input.prompt. "
                "Upgrade the package or run without --tone-prompt."
            ) from exc
        raise


def synthesize(request: TtsRequest) -> bytes:
    if texttospeech is None:
        raise RuntimeError(
            "google-cloud-texttospeech is not installed. Run `pip install -e .` first."
        )

    client = texttospeech.TextToSpeechClient()
    synthesis_input = _build_synthesis_input(request.text, request.tone_prompt)
    voice_kwargs = {
        "language_code": request.language_code,
        "name": request.voice_name,
    }
    if request.model_name:
        voice_kwargs["model_name"] = request.model_name
    try:
        voice = texttospeech.VoiceSelectionParams(**voice_kwargs)
    except TypeError as exc:
        if request.model_name:
            raise RuntimeError(
                "Installed google-cloud-texttospeech does not support voice.model_name. "
                "Upgrade the package or run without --model-name."
            ) from exc
        raise

    if request.output_format == "wav":
        encoding = texttospeech.AudioEncoding.LINEAR16
    elif request.output_format == "mp3":
        encoding = texttospeech.AudioEncoding.MP3
    else:
        raise ValueError(f"Unsupported output format: {request.output_format}")

    audio_config = texttospeech.AudioConfig(
        audio_encoding=encoding,
        sample_rate_hertz=request.sample_rate_hz,
    )
    response = client.synthesize_speech(
        input=synthesis_input,
        voice=voice,
        audio_config=audio_config,
    )
    return response.audio_content
