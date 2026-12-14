from .ConfigManager import ConfigManager
from lib.GeminiAI import GeminiAI

class ChatManager:
    def __init__(self):
        key = ConfigManager.get_geminiAi_key()
        if not key:
            raise ValueError("Set GEMINI_API_KEY in .env before starting.")
        self.genai = GeminiAI(key, ConfigManager.get_gemini_model_id())
        self.settings = ConfigManager.get_gemini_settings()
        self.instruction = ConfigManager.load_config().get("system_instruction", "")
    async def ask_gemini_ai(self, prompt):
        return await self.genai.generate_content(prompt, self.settings, self.instruction)
