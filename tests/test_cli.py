from __future__ import annotations

from contextlib import redirect_stdout
from io import StringIO
import unittest

from yt_tts_app import cli


class CliTests(unittest.TestCase):
    def test_list_scripts_command(self) -> None:
        out = StringIO()
        with redirect_stdout(out):
            exit_code = cli.main(["list-scripts"])
        self.assertEqual(exit_code, 0)
        self.assertIn("mystery_intro", out.getvalue())

    def test_generate_dry_run(self) -> None:
        out = StringIO()
        with redirect_stdout(out):
            exit_code = cli.main(["generate", "--script", "mystery_intro", "--dry-run"])
        self.assertEqual(exit_code, 0)
        self.assertIn("Dry run:", out.getvalue())
        self.assertIn("voice=en-US-Neural2-D", out.getvalue())

    def test_generate_dry_run_with_tone_prompt(self) -> None:
        out = StringIO()
        with redirect_stdout(out):
            exit_code = cli.main(
                [
                    "generate",
                    "--script",
                    "mystery_intro",
                    "--dry-run",
                    "--model-name",
                    "gemini-3.8-flash-tts",
                    "--voice-name",
                    "Algenib",
                    "--tone-prompt",
                    "Read aloud in a warm, welcoming tone.",
                ]
            )
        self.assertEqual(exit_code, 0)
        self.assertIn("transport=google-genai", out.getvalue())
        self.assertIn("model_name=gemini-3.8-flash-tts", out.getvalue())
        self.assertIn("tone_prompt=active", out.getvalue())

    def test_generate_omits_tone_prompt_without_gemini_model(self) -> None:
        out = StringIO()
        with redirect_stdout(out):
            cli.main(
                [
                    "generate",
                    "--script",
                    "mystery_intro",
                    "--dry-run",
                    "--tone-prompt",
                    "Read aloud in a warm, welcoming tone.",
                ]
            )
        self.assertIn("transport=google-cloud-texttospeech", out.getvalue())
        self.assertIn("tone_prompt=omitted", out.getvalue())

    def test_generate_enforces_max_input_chars(self) -> None:
        long_text = "x" * 20
        out = StringIO()
        with redirect_stdout(out):
            cli.main(
                [
                    "generate",
                    "--text",
                    long_text,
                    "--max-input-chars",
                    "5",
                    "--dry-run",
                ]
            )
        self.assertIn("in 4 request(s)", out.getvalue())

    def test_generate_verbose_chunks_prints_audit(self) -> None:
        out = StringIO()
        with redirect_stdout(out):
            cli.main(
                [
                    "generate",
                    "--text",
                    "Alpha beta gamma delta",
                    "--max-input-chars",
                    "8",
                    "--dry-run",
                    "--verbose-chunks",
                ]
            )
        output = out.getvalue()
        self.assertIn("Chunk audit: 4 request(s)", output)
        self.assertIn("Cost rate: EUR", output)
        self.assertIn("chunk 1: chars=5, bytes=5", output)
        self.assertIn("cost_eur=", output)
        self.assertIn("Chunk totals:", output)
        self.assertIn('preview="Alpha"', output)

    def test_verbose_chunks_rejects_negative_cost(self) -> None:
        with self.assertRaises(ValueError):
            cli.main(
                [
                    "generate",
                    "--text",
                    "hello world",
                    "--dry-run",
                    "--verbose-chunks",
                    "--cost-eur-per-1m-chars",
                    "-1",
                ]
            )

    def test_chunk_text_prefers_whitespace_boundaries(self) -> None:
        chunks = cli._chunk_text("one two three four", 7)
        self.assertEqual(chunks, ["one", "two", "three", "four"])

    def test_chunk_text_prefers_sentence_boundaries(self) -> None:
        text = "First sentence. Second sentence carries on."
        chunks = cli._chunk_text(text, 20)
        self.assertEqual(chunks, ["First sentence.", "Second sentence", "carries on."])

    def test_chunk_text_splits_long_tokens_when_needed(self) -> None:
        chunks = cli._chunk_text("superlongtoken", 5)
        self.assertEqual(chunks, ["super", "longt", "oken"])


if __name__ == "__main__":
    unittest.main()
