import unittest
from unittest.mock import AsyncMock, patch
from lib.GeminiAI import GeminiAI
from lib.LibVoice import LibVoice

class Tests(unittest.IsolatedAsyncioTestCase):
    def test_parse(self):
        self.assertEqual(GeminiAI._parse_response({"candidates":[{"content":{"parts":[{"text":"Hi"},{"text":"!"}]}}]}), "Hi!")
    def test_blocked(self):
        with self.assertRaises(ValueError):
            GeminiAI._parse_response({})
    async def test_speech_argument(self):
        with patch.object(LibVoice, "_run", new_callable=AsyncMock) as run:
            await LibVoice.say("hello; echo test")
            run.assert_awaited_once_with("termux-tts-speak", "--", "hello; echo test")
