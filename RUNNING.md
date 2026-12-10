# Running Cou YT TTS

## Setup

### Windows PowerShell

```powershell
py -3 -m venv .venv
.\.venv\Scripts\Activate.ps1
python -m pip install --upgrade pip setuptools wheel
python -m pip install -e .
Copy-Item .env.example .env
```

Edit `.env` and set:

```dotenv
GEMINI_API_KEY=your_key_here
```

### Ubuntu / Linux

```bash
python3 -m venv .venv
source .venv/bin/activate
python -m pip install --upgrade pip setuptools wheel
python -m pip install -e .
cp .env.example .env
```

If using Cloud Text-to-Speech voices, also configure ADC:

```bash
gcloud auth application-default login
gcloud config set project chronicles-of-the-unseen-yt
gcloud auth application-default set-quota-project chronicles-of-the-unseen-yt
```

## Verify without an API call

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

For Gemini, confirm the output includes:

```text
transport=google-genai
input_mode=text
model_name=gemini-3.8-flash-tts
tone_prompt=active
```

## Generate Gemini narration

Run from the repository root.

```powershell
.\scripts\run-script-narration.ps1 -ScriptName mystery_test
```

```bash
make run-script-narration SCRIPT=mystery_test
```

Output:

```text
output/mystery_test-narration-Algenib-gemini-3.8-flash-tts.wav
```

Do not run the PowerShell file as `run-script-narration.ps1` without the `.\` prefix.

The terminal may appear idle while a one-chunk Gemini request is in progress. A completed run prints `Generated ...`.

## Compare a Chirp 3 HD voice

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

Output:

```text
output/mystery_test-narration-en-US-Chirp3-HD-Charon.wav
```

Cloud voices use SSML prosody; Gemini uses plain text plus `speech_metadata.style`.

## Override or inspect the documentary style

Default source of truth:

```text
DEFAULT_NARRATION_STYLE_PROMPT in src/yt_tts_app/config.py
```

Explicit override:

```powershell
.\scripts\run-script-narration.ps1 `
  -ScriptName mystery_test `
  -TonePrompt "Quiet, restrained, and scholarly."
```

```bash
make run-script-narration \
  SCRIPT=mystery_test \
  TONE_PROMPT="Quiet, restrained, and scholarly."
```

## Add or refresh scripts

1. Add the script entry in `src/yt_tts_app/scripts.py`.
2. Verify it:

```bash
yt-tts list-scripts
```

3. Generate it:

```powershell
.\scripts\run-script-narration.ps1 -ScriptName <script_name>
```

Editable installs pick up Python source changes immediately. Re-run `python -m pip install -e .` after dependency changes.

## Troubleshooting

- **Script not recognized in PowerShell:** use `.\scripts\run-script-narration.ps1`, not `run-script-narration.ps1`.
- **Missing Gemini key:** put `GEMINI_API_KEY` in the repository `.env`, restart the terminal if necessary, and rerun a dry-run.
- **`google-genai` missing:** run `python -m pip install -e .`.
- **Cloud voice authentication error:** rerun the ADC commands above.
- **Output already exists:** narration wrappers pass `--overwrite` for the exact voice/model-specific filename.
