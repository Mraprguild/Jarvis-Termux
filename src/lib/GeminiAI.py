import asyncio
import re
import aiohttp

class GeminiAI:
    def __init__(self, api_key, model_id):
        self.api_key = api_key
        self.model_id = model_id.removeprefix("models/")
        self.base_url = "https://generativelanguage.googleapis.com/v1beta/models"
        self.history = []

    @staticmethod
    def _parse_response(data):
        parts = (data.get("candidates") or [{}])[0].get("content", {}).get("parts", [])
        text = "".join(p.get("text", "") for p in parts if not p.get("thought")).strip()
        if not text:
            raise ValueError("Gemini returned no text; response may be blocked.")
        return text

    async def generate_content(self, prompt, settings=None, instruction=""):
        settings = settings or {}
        contents = self.history + [{"role": "user", "parts": [{"text": prompt}]}]
        payload = {"contents": contents}
        if settings.get("generation_config"):
            payload["generationConfig"] = settings["generation_config"]
        if instruction:
            payload["systemInstruction"] = {"parts": [{"text": instruction}]}
        headers = {"x-goog-api-key": self.api_key}
        async with aiohttp.ClientSession(headers=headers, timeout=aiohttp.ClientTimeout(total=45)) as session:
            if self.model_id == "auto":
                models = []
                params = {}
                while True:
                    async with session.get(self.base_url, params=params) as response:
                        if response.status != 200:
                            raise ValueError(f"Model discovery failed: HTTP {response.status}")
                        data = await response.json()
                    models.extend(m["name"].removeprefix("models/") for m in data.get("models", []) if "generateContent" in m.get("supportedGenerationMethods", []) and re.fullmatch(r"gemini-[0-9.]+-flash(?:-lite)?", m.get("name", "").removeprefix("models/")))
                    if not data.get("nextPageToken"):
                        break
                    params = {"pageToken": data["nextPageToken"]}
                if not models:
                    raise ValueError("No stable Flash model found. Set GEMINI_MODEL explicitly.")
                self.model_id = max(models, key=lambda m: (tuple(map(int, m.split("-")[1].split("."))), not m.endswith("-lite")))
            if not re.fullmatch(r"[a-zA-Z0-9._-]+", self.model_id):
                raise ValueError("Invalid model identifier")
            for attempt in range(3):
                try:
                    async with session.post(f"{self.base_url}/{self.model_id}:generateContent", json=payload) as response:
                        if response.status == 200:
                            result = self._parse_response(await response.json())
                            self.history = (contents + [{"role": "model", "parts": [{"text": result}]}])[-20:]
                            return result
                        if response.status not in (429, 500, 502, 503, 504) or attempt == 2:
                            raise ValueError(f"Gemini HTTP {response.status}; check API key, model access and quota.")
                except (aiohttp.ClientError, asyncio.TimeoutError):
                    if attempt == 2:
                        raise ValueError("Gemini network request failed.") from None
                await asyncio.sleep(2 ** attempt)
