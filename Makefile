.PHONY: help list-scripts run-script run-script-warm run-script-friend dry-run verbose-chunks

# Default target
help:
	@echo "Cou YT TTS - Audio Generation Commands"
	@echo ""
	@echo "Available targets:"
	@echo "  make list-scripts              List all available built-in scripts"
	@echo "  make run-script SCRIPT=<name>  Generate standard audio from a script"
	@echo "  make run-script-warm SCRIPT=<name>  Generate with warm tone"
	@echo "  make run-script-friend SCRIPT=<name>  Generate with friendly instructional tone"
	@echo "  make dry-run SCRIPT=<name>     Test without generating audio"
	@echo "  make verbose-chunks SCRIPT=<name>  Audit chunk sizing before generation"
	@echo ""
	@echo "Voice customization:"
	@echo "  make run-script-warm SCRIPT=<name> WARM_VOICE=<voice_name>"
	@echo "  make run-script-friend SCRIPT=<name> WARM_VOICE=<voice_name>"
	@echo ""
	@echo "Example:"
	@echo "  make list-scripts"
	@echo "  make run-script SCRIPT=mystery_intro"
	@echo "  make run-script-warm SCRIPT=mystery_intro WARM_VOICE=Achernar"
	@echo ""

SCRIPT ?=
WARM_VOICE ?= Algenib

# List all available scripts
list-scripts:
	yt-tts list-scripts

# Standard generate (default voice and settings)
run-script:
	@if [ -z "$(SCRIPT)" ]; then \
		echo "Usage: make run-script SCRIPT=<script_name>"; \
		echo "Example: make run-script SCRIPT=mystery_intro"; \
		exit 1; \
	fi
	yt-tts generate \
		--script $(SCRIPT) \
		--output output/$(SCRIPT).wav \
		--overwrite

# Generate with warm, welcoming tone (Gemini model)
run-script-warm:
	@if [ -z "$(SCRIPT)" ]; then \
		echo "Usage: make run-script-warm SCRIPT=<script_name> [WARM_VOICE=<voice_name>]"; \
		echo "Example: make run-script-warm SCRIPT=mystery_intro"; \
		echo "         make run-script-warm SCRIPT=mystery_intro WARM_VOICE=Achernar"; \
		exit 1; \
	fi
	yt-tts generate \
		--script $(SCRIPT) \
		--language-code en-US \
		--model-name gemini-3.1-flash-tts-preview \
		--voice-name $(WARM_VOICE) \
		--tone-prompt "Read aloud in a warm, welcoming tone." \
		--output output/$(SCRIPT)-warm.wav \
		--overwrite

# Generate with friendly instructional tone (Gemini model)
run-script-friend:
	@if [ -z "$(SCRIPT)" ]; then \
		echo "Usage: make run-script-friend SCRIPT=<script_name> [WARM_VOICE=<voice_name>]"; \
		echo "Example: make run-script-friend SCRIPT=mystery_intro"; \
		echo "         make run-script-friend SCRIPT=mystery_intro WARM_VOICE=Achernar"; \
		exit 1; \
	fi
	yt-tts generate \
		--script $(SCRIPT) \
		--language-code en-US \
		--model-name gemini-3.1-flash-tts-preview \
		--voice-name $(WARM_VOICE) \
		--tone-prompt "Tone: Out loud. Style: Instructional. Pacing: Medium-fast speed but with clear pauses. Energy: Natural. Emphasis: No emphasis. Mood: Direct and straightforward, focusing on clarity and approachability. Pronunciation: Clear and accurate, especially for cooking terms. Overall: Friendly, approachable, and informative, suitable for a home cooking audience." \
		--max-input-chars 4500 \
		--output output/$(SCRIPT)-friend.wav \
		--overwrite

# Dry run (test without generating audio)
dry-run:
	@if [ -z "$(SCRIPT)" ]; then \
		echo "Usage: make dry-run SCRIPT=<script_name>"; \
		echo "Example: make dry-run SCRIPT=mystery_intro"; \
		exit 1; \
	fi
	yt-tts generate --script $(SCRIPT) --dry-run

# Verbose chunks (audit chunk sizing before synthesis)
verbose-chunks:
	@if [ -z "$(SCRIPT)" ]; then \
		echo "Usage: make verbose-chunks SCRIPT=<script_name>"; \
		echo "Example: make verbose-chunks SCRIPT=mystery_intro"; \
		exit 1; \
	fi
	yt-tts generate --script $(SCRIPT) --dry-run --verbose-chunks
