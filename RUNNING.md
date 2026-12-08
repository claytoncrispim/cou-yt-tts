# Running Cou YT TTS

This guide shows how to run the app locally with safe defaults.

## 1) Clone and enter the project

```bash
git clone https://github.com/claytoncrispim/cou-yt-tts.git
cd cou-yt-tts
```

## 2) Create and activate a virtual environment

### Ubuntu / Linux

```bash
python3 -m venv .venv
source .venv/bin/activate
```

### Windows PowerShell

```powershell
py -3 -m venv .venv
.\.venv\Scripts\Activate.ps1
```

## 3) Install dependencies

```bash
python -m pip install --upgrade pip setuptools wheel
python -m pip install -e .
```

## 3.5) Open in VS Code

Open the repository folder in VS Code. The workspace is configured to use the local .venv interpreter automatically and includes tasks for installing dependencies, running tests, and listing scripts.

## 4) Install Google Cloud CLI if needed

- Ubuntu / Linux: install it with your preferred package manager, then confirm `gcloud version` works.
- Windows: install the Google Cloud CLI from the official installer, then confirm `gcloud version` works.

## 5) Authenticate ADC (Application Default Credentials)

```bash
gcloud auth application-default login
gcloud config set project chronicles-of-the-unseen-yt
gcloud auth application-default set-quota-project chronicles-of-the-unseen-yt
```

## 6) Verify local setup (no API calls)

```bash
yt-tts --version
yt-tts list-scripts
yt-tts generate --script breakfast_intro --dry-run
PYTHONPATH=src python -m unittest discover -s tests -p 'test_*.py'
```

On Windows PowerShell, use:

```powershell
$env:PYTHONPATH = 'src'
python -m unittest discover -s tests -p 'test_*.py'
```

## 7) Generate real audio (uses your project credits)

Default voice is already set to `en-US-Chirp3-HD-Algenib`.

```bash
yt-tts generate \
  --script breakfast_intro \
  --output output/breakfast_intro_algenib.wav \
  --overwrite
```

## Each time you add a new script

If you only changed `src/yt_tts_app/scripts.py`, you usually do **not** need to reinstall.
This project uses editable install mode (`pip install -e .`), so code changes are picked up directly.

```bash
# 1) activate virtual environment
source .venv/bin/activate

# 2) optional, if you are syncing repo changes
git pull

# 3) confirm the new script key appears
yt-tts list-scripts

# 4) generate audio for the new script
yt-tts generate --script <new_script_name> --output output/<new_script_name>.wav --overwrite
```

Reinstall only when dependencies or packaging settings changed (for example `pyproject.toml`):

```bash
python -m pip install -e .
```

If you switch operating systems, recreate `.venv` on that OS and rerun `python -m pip install -e .`.

You can also use the Makefile shortcuts:

```bash
make run-script SCRIPT=<new_script_name>
make run-script-warm SCRIPT=<new_script_name>
```

To override the warm voice with Make:

```bash
make run-script-warm SCRIPT=<new_script_name> WARM_VOICE=Algenib
```

On Windows PowerShell (where `make` is usually unavailable), use:

```powershell
.\scripts\run-script.ps1 -ScriptName <new_script_name>
.\scripts\run-script-warm.ps1 -ScriptName <new_script_name>
```

To override the warm voice in PowerShell:

```powershell
.\scripts\run-script-warm.ps1 -ScriptName <new_script_name> -VoiceName Algenib
```

For script names with dashes/underscores, pass the value directly after `-ScriptName` (without `SCRIPT=`), for example:

```powershell
.\scripts\run-script-warm.ps1 -ScriptName air-fryer-chicken-wings_shorts
```

Example format for warm voice generation:

```bash
make run-script-warm SCRIPT=<script_name>
```

## Optional: custom text

```bash
yt-tts generate \
  --text "Welcome back to Cou." \
  --output output/custom_algenib.wav \
  --overwrite
```

## Optional: tone prompt (Gemini models only)

Tone prompts are not supported by standard voices like Algenib. If you use tone prompts, you must use a Gemini model and may need extra APIs enabled:

```bash
yt-tts generate \
  --script breakfast_intro \
  --model-name gemini-3.1-flash-tts-preview \
  --voice-name Achernar \
  --tone-prompt "Read aloud in a warm, welcoming tone." \
  --output output/breakfast_intro_gemini_warm.wav \
  --overwrite
```

## Troubleshooting

- `PERMISSION_DENIED ... requires a quota project`  
  Run:
  ```bash
  gcloud auth application-default set-quota-project chronicles-of-the-unseen-yt
  ```
- `Prompt is only supported for Gemini TTS`  
  Remove `--tone-prompt` or switch to a Gemini model.
- `Agent Platform API ... disabled` with Gemini  
  Enable required Gemini/Agent Platform APIs in the Google Cloud project first.
