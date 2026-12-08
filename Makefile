.PHONY: run-script run-script-warm

SCRIPT ?=
WARM_VOICE ?= Algenib

run-script:
	@if [ -z "$(SCRIPT)" ]; then \
		echo "Usage: make run-script SCRIPT=<script_name>"; \
		exit 1; \
	fi
	yt-tts generate \
		--script $(SCRIPT) \
		--output output/$(SCRIPT).wav \
		--overwrite

run-script-warm:
	@if [ -z "$(SCRIPT)" ]; then \
		echo "Usage: make run-script-warm SCRIPT=<script_name>"; \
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

run-script-friend:
	@if [ -z "$(SCRIPT)" ]; then \
		echo "Usage: make run-script-friend SCRIPT=<script_name>"; \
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