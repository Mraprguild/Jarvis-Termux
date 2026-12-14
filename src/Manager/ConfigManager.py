import os
from pathlib import Path
import yaml

class ConfigManager:
    CONFIG_FILE_PATH = Path(__file__).resolve().parents[2] / "config.yml"
    @classmethod
    def load_config(cls):
        with cls.CONFIG_FILE_PATH.open(encoding="utf-8") as file:
            data = yaml.safe_load(file) or {}
        if not isinstance(data, dict):
            raise ValueError("config.yml must contain a mapping")
        return data
    @classmethod
    def get_geminiAi_key(cls):
        return os.getenv("GEMINI_API_KEY") or os.getenv("GEMINIAI_KEY")
    @classmethod
    def get_gemini_model_id(cls):
        return os.getenv("GEMINI_MODEL") or cls.load_config().get("gemini_model_id", "auto")
    @classmethod
    def get_gemini_settings(cls):
        return {"generation_config": cls.load_config().get("generation_config", {})}
