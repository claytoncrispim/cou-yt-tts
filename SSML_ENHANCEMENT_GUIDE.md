# SSML & Narrative Enhancement Guide

## Scope

SSML enhancements apply to non-Gemini Cloud Text-to-Speech voices, such as:

- `en-US-Chirp3-HD-*`
- `en-US-Neural2-*`
- `en-US-Wavenet-*`
- `Studio` voices

Gemini TTS models, including `gemini-3.8-flash-tts`, use plain text plus `speech_metadata.style`. SSML tags are deliberately not injected into Gemini transcripts.

## Current SSML behavior

The narration wrappers pass `--enable-prosody`. For a non-Gemini voice, [ssml.py](src/yt_tts_app/ssml.py) applies:

- `1100ms` break at `[BEAT]` and double-newline paragraph boundaries
- `600ms` break after ellipses (`...`) and em-dashes (`—`)
- baseline `<prosody rate="88%" pitch="-1st">`
- `[REVEAL]...[/REVEAL]` as a flat `<prosody rate="82%" pitch="-2st">` segment
- XML escaping for script content
- balanced `<speak>`/`<prosody>` tags across chunk boundaries

Prosody is flat rather than nested: the baseline closes before a reveal and reopens afterward.

## Writing scripts

```text
Chronicles of the Unseen returns to the archive.

The final document was missing... except for one unexplained note.

[REVEAL]The note was dated thirty years after its author disappeared.[/REVEAL]

The record ends there.
```

## Test a Cloud voice

```powershell
.\scripts\run-script-narration.ps1 `
  -ScriptName mystery_test `
  -VoiceName en-US-Chirp3-HD-Charon `
  -DryRun `
  -VerboseChunks
```

```bash
make run-script-narration \
  SCRIPT=mystery_test \
  NARRATION_VOICE=en-US-Chirp3-HD-Charon \
  DRY_RUN=1 \
  VERBOSE_CHUNKS=1
```

The dry run should report:

```text
transport=google-cloud-texttospeech
input_mode=ssml
ssml_prosody=enabled
```

## Gemini behavior

For Algenib:

```powershell
.\scripts\run-script-narration.ps1 -ScriptName mystery_test -DryRun
```

The dry run should report:

```text
transport=google-genai
input_mode=text
ssml_prosody=disabled
```

Gemini pacing/style direction comes from `DEFAULT_NARRATION_STYLE_PROMPT` through `speech_metadata.style`; Cloud SSML markup is not sent.

## Chunk validation

Each non-Gemini SSML chunk is XML-parsed before synthesis. `_fix_cross_boundary_prosody()` closes the active prosody segment at a chunk boundary and reopens the same attributes in the next chunk. Empty prosody pairs are removed.
