# Cou YT TTS

Internal narration generator for the **Chronicles of the Unseen** channel. It supports:

- Gemini TTS through `google-genai`
- Google Cloud TTS voices through `google.cloud.texttospeech`
- SSML pacing and prosody for supported non-Gemini voices
- sentence-aware chunking and WAV output

## Setup

Create an OS-local virtual environment and install the project:

### Windows PowerShell

```powershell
py -3 -m venv .venv
.\.venv\Scripts\Activate.ps1
python -m pip install --upgrade pip setuptools wheel
python -m pip install -e .
```

### Ubuntu / Linux

```bash
python3 -m venv .venv
source .venv/bin/activate
python -m pip install --upgrade pip setuptools wheel
python -m pip install -e .
```

Do not copy `.venv` between Windows and Linux.

## Authentication

The CLI loads a local `.env` automatically.

For Gemini TTS, create `.env` in the repository root:

```dotenv
GEMINI_API_KEY=your_key_here
```

`.env` is ignored by Git. Use [.env.example](.env.example) as the template.

For Cloud Text-to-Speech voices, use Application Default Credentials:

```bash
gcloud auth application-default login
gcloud config set project chronicles-of-the-unseen-yt
gcloud auth application-default set-quota-project chronicles-of-the-unseen-yt
```

## Available scripts

```bash
yt-tts list-scripts
```

## Generate Gemini narration

The narration helper defaults to:

- voice: `Algenib`
- model: `gemini-3.8-flash-tts`
- style: `DEFAULT_NARRATION_STYLE_PROMPT` from `src/yt_tts_app/config.py`
- API path: `google-genai` / `v1beta`
- input mode: plain text with `speech_metadata.style`

### Windows PowerShell

Run from the repository root:

```powershell
.\scripts\run-script-narration.ps1 -ScriptName mystery_test
```

Do not omit the `.\` prefix.

### Ubuntu / Linux

```bash
make run-script-narration SCRIPT=mystery_test
```

The default output is:

```text
output/mystery_test-narration-Algenib-gemini-3.8-flash-tts.wav
```

The CLI may appear idle while a single API chunk is generated; it prints the output path when complete.

## Compare other voices

Cloud voices continue using `google.cloud.texttospeech` with SSML enabled:

```powershell
.\scripts\run-script-narration.ps1 `
  -ScriptName mystery_test `
  -VoiceName en-US-Chirp3-HD-Charon
```

```bash
make run-script-narration \
  SCRIPT=mystery_test \
  NARRATION_VOICE=en-US-Chirp3-HD-Charon
```

This creates a separate file:

```text
output/mystery_test-narration-en-US-Chirp3-HD-Charon.wav
```

## Dry run and chunk audit

Dry runs make no synthesis request:

```powershell
.\scripts\run-script-narration.ps1 `
  -ScriptName mystery_test `
  -DryRun `
  -VerboseChunks
```

```bash
make run-script-narration \
  SCRIPT=mystery_test \
  DRY_RUN=1 \
  VERBOSE_CHUNKS=1
```

The output reports:

- selected voice
- `google-genai` or `google-cloud-texttospeech` transport
- `text` or `ssml` input mode
- active/omitted model and tone prompt
- resolved output filename
- chunk sizes and estimates

## Override the narration style

```powershell
.\scripts\run-script-narration.ps1 `
  -ScriptName mystery_test `
  -TonePrompt "Read with restrained, scholarly intensity."
```

```bash
make run-script-narration \
  SCRIPT=mystery_test \
  TONE_PROMPT="Read with restrained, scholarly intensity."
```

When no override is supplied, both wrappers read `DEFAULT_NARRATION_STYLE_PROMPT` from [config.py](src/yt_tts_app/config.py).

## Direct CLI

Gemini:

```bash
yt-tts generate \
  --script mystery_test \
  --voice-name Algenib \
  --model-name gemini-3.8-flash-tts \
  --tone-prompt "Read with restrained, scholarly intensity." \
  --enable-prosody \
  --dry-run \
  --verbose-chunks
```

`--enable-prosody` is accepted for shared wrappers, but Gemini uses plain text plus `speech_metadata.style`; SSML tags are not injected for Gemini.

Cloud TTS with SSML:

```bash
yt-tts generate \
  --script mystery_test \
  --voice-name en-US-Chirp3-HD-Charon \
  --enable-prosody \
  --output output/mystery_test-charon.wav \
  --overwrite
```

## Configuration reference

| Setting | Location |
|---|---|
| Generic CLI defaults | `src/yt_tts_app/config.py` |
| Documentary prompt | `DEFAULT_NARRATION_STYLE_PROMPT` in `src/yt_tts_app/config.py` |
| Narration wrapper defaults | `Makefile`, `scripts/run-script-narration.ps1` |
| Gemini SDK routing | `src/yt_tts_app/google_tts.py` |
| SSML preprocessing | `src/yt_tts_app/ssml.py` |
| Chunking, dry-run, filename logic | `src/yt_tts_app/cli.py` |

## More documentation

- [RUNNING.md](RUNNING.md): setup and operating commands
- [SSML_ENHANCEMENT_GUIDE.md](SSML_ENHANCEMENT_GUIDE.md): pacing and Cloud TTS SSML behavior
- [CHANGELOG.md](CHANGELOG.md): notable repository changes

## Safety notes

- Never commit `.env`, API keys, service-account JSON, or ADC files.
- Use `--dry-run` before paid generation.
- `--max-input-chars` defaults to `4500`; long scripts are split and the generated WAV chunks are combined.
- Gemini cost figures are character-based budget estimates; actual billing is token/audio based.
- Re-running the same script + voice + model overwrites that exact output file; changing voice/model creates a separate file.
