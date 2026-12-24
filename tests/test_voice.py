import unittest

from voice import SpeakingStyle, Voice


class VoiceTests(unittest.TestCase):
    def test_a_british_voice_speaks_british_english(self):
        # Arrange
        voice = Voice("bf_emma")
        # Act
        language = voice.language_code
        # Assert
        self.assertEqual(language, "b")

    def test_a_name_that_is_not_an_english_kokoro_voice_is_refused(self):
        # Arrange
        name = "zf_xiaobei"
        # Act and Assert
        with self.assertRaises(ValueError):
            Voice(name)

    def test_a_speed_too_slow_or_too_fast_to_follow_is_refused(self):
        for speed in (0, 0.4, 2.1, "fast", True):
            with self.subTest(speed=speed):
                # Act and Assert
                with self.assertRaises(ValueError):
                    SpeakingStyle(Voice("af_heart"), speed)

    def test_a_mistyped_voice_kokoro_does_not_have_is_refused(self):
        # Act and Assert
        with self.assertRaises(ValueError):
            Voice("af_hart")


if __name__ == "__main__":
    unittest.main()
