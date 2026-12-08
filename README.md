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

**GCP Authentication** (same on all platforms):

```bash
gcloud auth application-default login
gcloud config set project chronicles-of-the-unseen-yt
gcloud auth application-default set-quota-project chronicles-of-the-unseen-yt
```

or set `GOOGLE_APPLICATION_CREDENTIALS` to a service account key path.

> ⚠️ **Important**: If you switch between Windows and Ubuntu, recreate the virtual environment on each OS; do not copy `.venv` across platforms.

### Quick Access Alias (Linux/macOS)

For convenience, add this alias to your `.bashrc` or `.zshrc` to auto-activate the virtual environment:

```bash
alias work-cou-yt='cd ~/dev-projects/cou-yt-tts && source .venv/bin/activate'
```

Then reload your shell:
```bash
source ~/.bashrc  # or source ~/.zshrc
```

Now you can simply type:
```bash
work-cou-yt
```

This will navigate to the project and activate the virtual environment in one command. Ready to run `make` commands immediately!

## Available Scripts

The following built-in scripts are available for audio generation:

```
mystery_intro
```

List them anytime with:

```bash
yt-tts list-scripts
```

## Generating Audio

### Quick Start

Generate a default WAV file from a built-in script:

**Ubuntu/Linux:**
```bash
yt-tts generate --script mystery_intro
```

**Windows PowerShell:**
```powershell
python -m yt_tts_app.cli generate --script mystery_intro
```

**Using Makefile (Ubuntu/Linux only):**
```bash
make run-script SCRIPT=mystery_intro
```

By default, generation uses voice `en-US-Chirp3-HD-Algenib` for consistency and outputs to `output/<script_name>.wav`.

### Generate Specific Styles

#### 1. **Standard Generate** (Default voice and settings)

**Ubuntu/Linux - CLI:**
```bash
yt-tts generate --script mystery_intro
```

**Ubuntu/Linux - Makefile:**
```bash
make run-script SCRIPT=mystery_intro
```

**Windows PowerShell - Direct:**
```powershell
python -m yt_tts_app.cli generate --script mystery_intro
```

**Windows PowerShell - Helper Script:**
```powershell
.\scripts\run-script.ps1 -ScriptName mystery_intro
```

#### 2. **Documentary Narration Tone Generate** (Gemini model with calm, documentary narration)

**Ubuntu/Linux - CLI:**
```bash
yt-tts generate \
  --script mystery_intro \
  --language-code en-US \
  --model-name gemini-3.1-flash-tts-preview \
  --voice-name Algenib \
  --tone-prompt "Tone: Calm. Style: Documentary. Pacing: Medium speed but with clear pauses. Energy: Natural. Emphasis: No emphasis. Mood: Direct and straightforward, focusing on clarity and approachability. Pronunciation: Clear and accurate. Overall: Mysterious, solemn, subdued." \
  --max-input-chars 4500 \
  --output output/mystery_intro-narration.wav \
  --overwrite
```

**Ubuntu/Linux - Makefile:**
```bash
make run-script-narration SCRIPT=mystery_intro
# Or with custom voice:
make run-script-narration SCRIPT=mystery_intro NARRATION_VOICE=Achernar
```

**Windows PowerShell - Direct:**
```powershell
python -m yt_tts_app.cli generate `
  --script mystery_intro `
  --language-code en-US `
  --model-name gemini-3.1-flash-tts-preview `
  --voice-name Algenib `
  --tone-prompt "Tone: Calm. Style: Documentary. Pacing: Medium speed but with clear pauses. Energy: Natural. Emphasis: No emphasis. Mood: Direct and straightforward, focusing on clarity and approachability. Pronunciation: Clear and accurate. Overall: Mysterious, solemn, subdued." `
  --max-input-chars 4500 `
  --output output/mystery_intro-narration.wav `
  --overwrite
```

**Windows PowerShell - Helper Script:**
```powershell
.\scripts\run-script-narration.ps1 -ScriptName mystery_intro
# Or with custom voice:
.\scripts\run-script-narration.ps1 -ScriptName mystery_intro -VoiceName Achernar
```

#### 3. **Warm Tone Generate** (Gemini model with warm, welcoming tone)

**Ubuntu/Linux - CLI:**
```bash
yt-tts generate \
  --script mystery_intro \
  --language-code en-US \
  --model-name gemini-3.1-flash-tts-preview \
  --voice-name Algenib \
  --tone-prompt "Read aloud in a warm, welcoming tone." \
  --output output/mystery_intro-warm.wav \
  --overwrite
```

**Ubuntu/Linux - Makefile:**
```bash
make run-script-warm SCRIPT=mystery_intro
# Or with custom voice:
make run-script-warm SCRIPT=mystery_intro WARM_VOICE=Achernar
```

**Windows PowerShell - Direct:**
```powershell
python -m yt_tts_app.cli generate `
  --script mystery_intro `
  --language-code en-US `
  --model-name gemini-3.1-flash-tts-preview `
  --voice-name Algenib `
  --tone-prompt "Read aloud in a warm, welcoming tone." `
  --output output/mystery_intro-warm.wav `
  --overwrite
```

**Windows PowerShell - Helper Script:**
```powershell
.\scripts\run-script-warm.ps1 -ScriptName mystery_intro
# Or with custom voice:
.\scripts\run-script-warm.ps1 -ScriptName mystery_intro -VoiceName Achernar
```

#### 4. **Friend Tone Generate** (Gemini model with instructional, friendly tone)

**Ubuntu/Linux - CLI:**
```bash
yt-tts generate \
  --script mystery_intro \
  --language-code en-US \
  --model-name gemini-3.1-flash-tts-preview \
  --voice-name Algenib \
  --tone-prompt "Tone: Out loud. Style: Instructional. Pacing: Medium-fast speed but with clear pauses. Energy: Natural. Emphasis: No emphasis. Mood: Direct and straightforward, focusing on clarity and approachability. Pronunciation: Clear and accurate, especially for cooking terms. Overall: Friendly, approachable, and informative, suitable for a home cooking audience." \
  --max-input-chars 4500 \
  --output output/mystery_intro-friend.wav \
  --overwrite
```

**Ubuntu/Linux - Makefile:**
```bash
make run-script-friend SCRIPT=mystery_intro
# Or with custom voice:
make run-script-friend SCRIPT=mystery_intro WARM_VOICE=Achernar
```

**Windows PowerShell - Direct:**
```powershell
python -m yt_tts_app.cli generate `
  --script mystery_intro `
  --language-code en-US `
  --model-name gemini-3.1-flash-tts-preview `
  --voice-name Algenib `
  --tone-prompt "Tone: Out loud. Style: Instructional. Pacing: Medium-fast speed but with clear pauses. Energy: Natural. Emphasis: No emphasis. Mood: Direct and straightforward, focusing on clarity and approachability. Pronunciation: Clear and accurate, especially for cooking terms. Overall: Friendly, approachable, and informative, suitable for a home cooking audience." `
  --max-input-chars 4500 `
  --output output/mystery_intro-friend.wav `
  --overwrite
```

**Windows PowerShell - Helper Script:**
```powershell
.\scripts\run-script-friend.ps1 -ScriptName mystery_intro
# Or with custom voice:
.\scripts\run-script-friend.ps1 -ScriptName mystery_intro -VoiceName Achernar
```

### Advanced Options

#### Dry Run (Test without generating audio)

**Ubuntu/Linux:**
```bash
yt-tts generate --script mystery_intro --dry-run
```

**Windows PowerShell - Direct:**
```powershell
python -m yt_tts_app.cli generate --script mystery_intro --dry-run
```

**Windows PowerShell - Helper Script:**
```powershell
.\scripts\run-script-friend.ps1 -ScriptName mystery_intro -DryRun
```

#### Verbose Chunks (Audit chunk-level sizing before synthesis)

**Ubuntu/Linux:**
```bash
yt-tts generate --script mystery_intro --dry-run --verbose-chunks
```

**Windows PowerShell - Direct:**
```powershell
python -m yt_tts_app.cli generate --script mystery_intro --dry-run --verbose-chunks
```

**Windows PowerShell - Helper Script:**
```powershell
.\scripts\run-script-friend.ps1 -ScriptName mystery_intro -DryRun -VerboseChunks
```

#### Custom Pricing Estimate (EUR per 1M characters)

**Ubuntu/Linux:**
```bash
yt-tts generate --script mystery_intro --dry-run --verbose-chunks --cost-eur-per-1m-chars 24.50
```

**Windows PowerShell - Direct:**
```powershell
python -m yt_tts_app.cli generate --script mystery_intro --dry-run --verbose-chunks --cost-eur-per-1m-chars 24.50
```

**Windows PowerShell - Helper Script:**
```powershell
.\scripts\run-script-friend.ps1 -ScriptName mystery_intro -DryRun -VerboseChunks -CostEurPer1MChars 24.50
```

#### Custom Text (instead of built-in script)

**Ubuntu/Linux:**
```bash
yt-tts generate --text "Hello from Cou"
```

**Windows PowerShell:**
```powershell
python -m yt_tts_app.cli generate --text "Hello from Cou"
```

#### Custom Output Path

**Ubuntu/Linux:**
```bash
yt-tts generate --script mystery_intro --output custom_output/my_audio.wav --overwrite
```

**Windows PowerShell:**
```powershell
python -m yt_tts_app.cli generate --script mystery_intro --output custom_output/my_audio.wav --overwrite
```

#### Different Audio Format (MP3)

**Ubuntu/Linux:**
```bash
yt-tts generate --script mystery_intro --output output/mystery_intro.mp3
```

**Windows PowerShell:**
```powershell
python -m yt_tts_app.cli generate --script mystery_intro --output output/mystery_intro.mp3
```

#### Custom Voice Name

**Ubuntu/Linux:**
```bash
yt-tts generate --script mystery_intro --voice-name Achernar
```

**Windows PowerShell:**
```powershell
python -m yt_tts_app.cli generate --script mystery_intro --voice-name Achernar
```

### Complete Command Reference

For a full list of all available options:

**Ubuntu/Linux:**
```bash
yt-tts generate --help
```

**Windows PowerShell:**
```powershell
python -m yt_tts_app.cli generate --help
```

## Configuration Reference

Voice and tone configurations are located in multiple places depending on how you want to customize them:

| Location | Setting | Current Value | Edit For |
|----------|---------|----------------|----------|
| `src/yt_tts_app/config.py` line 9 | DEFAULT_VOICE_NAME | `en-US-Chirp3-HD-Algenib` | Global default voice |
| `src/yt_tts_app/config.py` line 10 | DEFAULT_TONE_PROMPT | `None` (empty) | Global default tone |
| `src/yt_tts_app/cli.py` lines 60-78 | CLI Arguments | `--voice-name`, `--tone-prompt`, `--model-name` | Per-command overrides |
| `Makefile` line 56 | run-script-narration tone | Documentary narration prompt | Narration tone preset (Linux/Mac) |
| `Makefile` line 76 | run-script-warm tone | `"Read aloud in a warm, welcoming tone."` | Warm tone preset (Linux/Mac) |
| `Makefile` line 94 | run-script-friend tone | Long instructional prompt | Friend tone preset (Linux/Mac) |
| `scripts/run-script-narration.ps1` line 36-37 | Narration tone | Documentary narration prompt | Narration tone preset (Windows) |
| `scripts/run-script-warm.ps1` line 36-37 | Warm tone | `"Read aloud in a warm, welcoming tone."` | Warm tone preset (Windows) |
| `scripts/run-script-friend.ps1` line 36-37 | Friend tone | Long instructional prompt | Friend tone preset (Windows) |
| `README.md` | Examples | Various | Documentation examples |

**Note:** Makefile, PowerShell, and tone prompts across all three styles (narration, warm, friend) should be kept synchronized for a consistent user experience across platforms.

**To customize for Chronicles of the Unseen:**

1. Update **Makefile** lines 56, 76 & 94 with historical/mysterious tone prompts for all three styles
2. Update **PowerShell scripts** to match (keep in sync for narration, warm, and friend)
3. Update **README.md** examples if needed
4. Optionally update **config.py** for global defaults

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
