from __future__ import annotations

from pathlib import Path
import tempfile
import unittest
import wave

from yt_tts_app.audio import wrap_linear16_as_wav, write_audio_file


class AudioHelpersTests(unittest.TestCase):
    def test_wrap_linear16_as_wav_creates_valid_wav(self) -> None:
        raw = (b"\x00\x00" * 200)
        wav_bytes = wrap_linear16_as_wav(raw, sample_rate_hz=24000)
        self.assertTrue(wav_bytes.startswith(b"RIFF"))
        self.assertIn(b"WAVE", wav_bytes[:16])

    def test_write_audio_file_creates_file(self) -> None:
        with tempfile.TemporaryDirectory() as tmp_dir:
            output = Path(tmp_dir) / "sample.wav"
            write_audio_file(
                audio_content=b"\x00\x00" * 50,
                output_path=output,
                output_format="wav",
                sample_rate_hz=24000,
            )
            self.assertTrue(output.exists())
            with wave.open(str(output), "rb") as wav_file:
                self.assertEqual(wav_file.getframerate(), 24000)


if __name__ == "__main__":
    unittest.main()
