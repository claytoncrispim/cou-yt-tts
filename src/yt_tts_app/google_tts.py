"""Google Cloud Text-to-Speech integration."""

from __future__ import annotations

from dataclasses import dataclass
from html import unescape as html_unescape
from io import BytesIO
import os
import re
import sys
import wave

try:
    from google.api_core import exceptions as google_exceptions
    from google.cloud import texttospeech
except ImportError:  # pragma: no cover
    google_exceptions = None
    texttospeech = None

try:
    from google import genai
    from google.genai import types as genai_types
except ImportError:  # pragma: no cover
    genai = None
    genai_types = None


@dataclass(frozen=True)
class TtsRequest:
    text: str
    language_code: str
    sample_rate_hz: int
    output_format: str
    voice_name: str | None = None
    model_name: str | None = None
    tone_prompt: str | None = None
    is_ssml: bool = False


_STANDARD_VOICE_RE = re.compile(r"^[a-z]{2}-[A-Z]{2}-(Neural2|Wavenet|Chirp3-HD|Studio)-")
_GEMINI_VOICE_NAMES = {"Algenib", "Achernar"}
_SSML_TAG_RE = re.compile(r"</?[^>]+?>")
_SSML_BREAK_RE = re.compile(r"<break\b[^>]*/?>", re.IGNORECASE)


def _is_standard_google_cloud_voice(voice_name: str | None) -> bool:
    return bool(voice_name and _STANDARD_VOICE_RE.match(voice_name))


def _is_gemini_model_name(model_name: str | None) -> bool:
    return bool(model_name and model_name.lower().startswith("gemini-"))


def _is_gemini_tts_voice(voice_name: str | None, model_name: str | None) -> bool:
    if _is_gemini_model_name(model_name):
        return True
    if not voice_name:
        return False
    if _is_standard_google_cloud_voice(voice_name):
        return False
    return voice_name in _GEMINI_VOICE_NAMES


def _build_synthesis_input(
    text: str,
    tone_prompt: str | None,
    is_ssml: bool = False,
    use_gemini_options: bool = False,
):
    """Build synthesis input, supporting both plain text and SSML."""
    if is_ssml:
        input_kwargs = {"ssml": text}
    else:
        input_kwargs = {"text": text}

    if use_gemini_options and tone_prompt:
        input_kwargs["prompt"] = tone_prompt
    try:
        return texttospeech.SynthesisInput(**input_kwargs)
    except TypeError as exc:
        if use_gemini_options and tone_prompt:
            raise RuntimeError(
                "Installed google-cloud-texttospeech does not support input.prompt. "
                "Upgrade the package or run without --tone-prompt."
            ) from exc
        raise


def _ssml_to_text(ssml: str) -> str:
    text = _SSML_BREAK_RE.sub(" ... ", ssml)
    text = _SSML_TAG_RE.sub("", text)
    text = html_unescape(text)
    text = re.sub(r"\s+", " ", text).strip()
    return text


def _is_voice_ssml_unsupported_error(exc: Exception) -> bool:
    message = str(exc).lower()
    return "does not support ssml input" in message


def _is_unsupported_model_error(exc: Exception) -> bool:
    message = str(exc).lower()
    has_model_hint = "model" in message
    unsupported_hint = any(
        token in message
        for token in (
            "unsupported",
            "not supported",
            "not found",
            "unknown",
            "invalid",
            "not available",
        )
    )
    return has_model_hint and unsupported_hint


def _extract_audio_bytes_from_genai_response(response) -> bytes:
    candidates = getattr(response, "candidates", None) or []
    for candidate in candidates:
        content = getattr(candidate, "content", None)
        parts = getattr(content, "parts", None) or []
        for part in parts:
            inline_data = getattr(part, "inline_data", None)
            if inline_data is None:
                continue
            data = getattr(inline_data, "data", None)
            if data:
                return data

    raise RuntimeError(
        "Gemini TTS response did not contain inline audio data. "
        "Verify model/voice availability and API response format."
    )


def _normalize_genai_audio_to_linear16(
    audio_bytes: bytes,
    sample_rate_hz: int,
) -> bytes:
    """Normalize Gemini WAV/default output or raw PCM for chunk concatenation."""
    if not audio_bytes.startswith(b"RIFF"):
        return audio_bytes

    with wave.open(BytesIO(audio_bytes), "rb") as wav_file:
        if wav_file.getnchannels() != 1:
            raise RuntimeError("Gemini TTS returned WAV with unsupported channel count.")
        if wav_file.getsampwidth() != 2:
            raise RuntimeError("Gemini TTS returned WAV with unsupported sample width.")
        if wav_file.getcomptype() != "NONE":
            raise RuntimeError("Gemini TTS returned compressed WAV, expected PCM.")
        if wav_file.getframerate() != sample_rate_hz:
            raise RuntimeError(
                "Gemini TTS WAV sample rate "
                f"({wav_file.getframerate()} Hz) does not match requested output "
                f"({sample_rate_hz} Hz)."
            )
        return wav_file.readframes(wav_file.getnframes())


def _synthesize_with_google_genai(request: TtsRequest) -> bytes:
    if genai is None or genai_types is None:
        raise RuntimeError(
            "google-genai is not installed. Run `pip install -e .` first."
        )

    if not request.model_name or not _is_gemini_model_name(request.model_name):
        raise ValueError("Gemini synthesis requires --model-name starting with 'gemini-'.")

    if request.output_format != "wav":
        raise ValueError("Gemini synthesis path currently supports --format wav only.")

    part_kwargs = {"text": request.text}
    if request.tone_prompt:
        part_kwargs["speech_metadata"] = genai_types.SpeechMetadata(style=request.tone_prompt)

    content = genai_types.Content(role="user", parts=[genai_types.Part(**part_kwargs)])
    config = genai_types.GenerateContentConfig(
        response_modalities=["AUDIO"],
        speech_config=genai_types.SpeechConfig(
            voice_config=genai_types.VoiceConfig(
                prebuilt_voice_config=genai_types.PrebuiltVoiceConfig(
                    voice_name=request.voice_name or "Algenib"
                )
            )
        ),
    )

    api_key = os.getenv("GEMINI_API_KEY") or os.getenv("GOOGLE_API_KEY")
    project = os.getenv("GOOGLE_CLOUD_PROJECT") or os.getenv("GCLOUD_PROJECT")
    location = os.getenv("GOOGLE_CLOUD_LOCATION") or "us-central1"
    try:
        if api_key:
            client = genai.Client(api_key=api_key, http_options={"api_version": "v1beta"})
        elif project:
            client = genai.Client(
                vertexai=True,
                project=project,
                location=location,
                http_options={"api_version": "v1beta"},
            )
        else:
            client = genai.Client(http_options={"api_version": "v1beta"})
    except Exception as exc:
        raise RuntimeError(
            "Unable to initialize google-genai client. Set GEMINI_API_KEY, "
            "or configure Vertex AI via GOOGLE_CLOUD_PROJECT (and optional GOOGLE_CLOUD_LOCATION)."
        ) from exc
    try:
        response = client.models.generate_content(
            model=request.model_name,
            contents=[content],
            config=config,
        )
    except Exception as exc:
        if _is_unsupported_model_error(exc):
            raise RuntimeError(
                f"Model '{request.model_name}' appears unsupported by the Gemini API endpoint/SDK. "
                "Verify model availability, project allowlist, and google-genai version."
            ) from exc
        raise

    audio_bytes = _extract_audio_bytes_from_genai_response(response)
    return _normalize_genai_audio_to_linear16(audio_bytes, request.sample_rate_hz)


def synthesize(request: TtsRequest) -> bytes:
    use_gemini_options = _is_gemini_tts_voice(request.voice_name, request.model_name)
    use_genai = use_gemini_options and _is_gemini_model_name(request.model_name)

    if use_genai:
        return _synthesize_with_google_genai(request)

    if use_gemini_options and not use_genai:
        raise ValueError(
            "Gemini voice selected but model_name is missing or not a gemini-* model. "
            "Set --model-name (for example: gemini-3.8-flash-tts)."
        )

    if texttospeech is None:
        raise RuntimeError(
            "google-cloud-texttospeech is not installed. Run `pip install -e .` first."
        )

    client = texttospeech.TextToSpeechClient()
    use_ssml_input = request.is_ssml
    synthesis_input = _build_synthesis_input(
        request.text,
        request.tone_prompt,
        use_ssml_input,
        use_gemini_options=False,
    )
    voice_kwargs = {
        "language_code": request.language_code,
        "name": request.voice_name,
    }
    try:
        voice = texttospeech.VoiceSelectionParams(**voice_kwargs)
    except TypeError as exc:
        raise RuntimeError(
            "Installed google-cloud-texttospeech does not support requested voice parameters."
        ) from exc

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
    try:
        response = client.synthesize_speech(
            input=synthesis_input,
            voice=voice,
            audio_config=audio_config,
        )
    except Exception as exc:
        should_fallback = (
            use_ssml_input
            and google_exceptions is not None
            and isinstance(exc, google_exceptions.InvalidArgument)
            and _is_voice_ssml_unsupported_error(exc)
        )
        if not should_fallback:
            raise

        fallback_text = _ssml_to_text(request.text)
        print(
            "Warning: selected voice does not support SSML input. "
            "Retrying this chunk with plain text input.",
            file=sys.stderr,
        )
        fallback_input = _build_synthesis_input(
            fallback_text,
            request.tone_prompt,
            is_ssml=False,
            use_gemini_options=False,
        )
        response = client.synthesize_speech(
            input=fallback_input,
            voice=voice,
            audio_config=audio_config,
        )
    return response.audio_content
