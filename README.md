# Cou YT TTS

Internal-only scaffold for a local Python app that will use Google Cloud Text-to-Speech for YouTube Shorts narration.

## Goal

- generate narration audio with Google Cloud TTS
- keep reusable narration text in code
- expose a simple local CLI
- keep usage conservative because the linked Google Cloud project has limited credits

## Setup

Create a virtual environment in the project root and install the package in editable mode.

### Ubuntu / Linux

```bash
python3 -m venv .venv
source .venv/bin/activate
python -m pip install --upgrade pip setuptools wheel
python -m pip install -e .
```

### Windows PowerShell

```powershell
py -3 -m venv .venv
.\.venv\Scripts\Activate.ps1
python -m pip install --upgrade pip setuptools wheel
python -m pip install -e .
```

Authenticate with Google Cloud ADC:

```bash
gcloud auth application-default login
gcloud config set project chronicles-of-the-unseen-yt
gcloud auth application-default set-quota-project chronicles-of-the-unseen-yt
```

or set `GOOGLE_APPLICATION_CREDENTIALS` to a service account key path.

If you switch between Windows and Ubuntu, recreate the virtual environment on each OS; do not copy `.venv` across platforms.

## Usage

List built-in scripts:

```bash
yt-tts list-scripts
```

Generate WAV from a built-in script:

```bash
yt-tts generate --script breakfast_intro
```

By default, generation uses voice `en-US-Chirp3-HD-Algenib` for consistency.

Generate from custom text:

```bash
yt-tts generate --text "Hello from Cou"
```

Generate with a tone/style prompt:

```bash
yt-tts generate \
  --script breakfast_intro \
  --model-name gemini-3.1-flash-tts-preview \
  --voice-name Achernar \
  --tone-prompt "Read aloud in a warm, welcoming tone."
```

Run without calling Google Cloud:

```bash
yt-tts generate --script breakfast_intro --dry-run
```

Audit chunk-level sizing and previews before synthesis:

```bash
yt-tts generate --script breakfast_intro --dry-run --verbose-chunks
```

Tune the estimate rate (EUR) explicitly:

```bash
yt-tts generate --script breakfast_intro --dry-run --verbose-chunks --cost-eur-per-1m-chars 24.50
```

On Windows PowerShell, if `make` is not installed, use the helper scripts:

```powershell
.\scripts\run-script.ps1 -ScriptName breakfast_intro
.\scripts\run-script-warm.ps1 -ScriptName breakfast_intro
```

Enable chunk audit output in PowerShell:

```powershell
.\scripts\run-script-friend.ps1 -ScriptName choc-coconut-bars_video -DryRun -VerboseChunks
```

Override pricing in PowerShell (EUR per 1M chars):

```powershell
.\scripts\run-script-friend.ps1 -ScriptName choc-coconut-bars_video -DryRun -VerboseChunks -CostEurPer1MChars 24.50
```

All PowerShell helper scripts now pass `--max-input-chars` (default `4500`).
Override it when needed:

```powershell
.\scripts\run-script-friend.ps1 -ScriptName choc-coconut-bars_video -MaxInputChars 4800
```

Warm generation defaults to voice `Algenib`; you can override it with:

- Make (Linux/Ubuntu): `make run-script-warm SCRIPT=<name> WARM_VOICE=<voice_name>`
- PowerShell (Windows): `.\scripts\run-script-warm.ps1 -ScriptName <name> -VoiceName <voice_name>`

## Internal and credit-safety notes

- internal use only
- `--max-input-chars` defaults to `4500` as a safety margin under the 5,000-byte API content limit
- inputs longer than `--max-input-chars` are split into multiple requests and merged into one output file
- `--verbose-chunks` prints per-chunk character count, UTF-8 byte count, and a text preview
- cost output is shown in EUR; use `--cost-eur-per-1m-chars` (or `--cost-usd-per-1m-chars` with `--eur-per-usd`) to override the estimate rate
- for Gemini models, the EUR figure is a character-based budget estimate; actual billing is token-based
- prefer built-in scripts and short inputs to keep costs predictable
- use `--dry-run` before generation when validating settings
- use `--tone-prompt` with `--model-name` set to a Gemini TTS model
- credentials must stay outside the repository
- Gemini tone prompting may require additional APIs (e.g., Agent Platform/Vertex) in your project

## Security

- This public repository does not grant access to your Google Cloud credits by itself.
- Your credits can only be used by others if credentials are leaked.
- Never commit service account JSON keys, tokens, or `.env` files.
- Never share local ADC files (for example, under `~/.config/gcloud/`).
- If credentials are exposed, revoke/rotate them immediately in Google Cloud.

## Status

MVP CLI is implemented (scripts listing + audio generation).
