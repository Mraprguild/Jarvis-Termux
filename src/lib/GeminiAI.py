import asyncio
import re
import aiohttp

class GeminiAI:
    def __init__(self, api_key, model_id):
        self.api_key = api_key.strip()
        self.model_id = model_id.removeprefix("models/")
        self.base_url = "https://generativelanguage.googleapis.com/v1beta/models"
        self.history = []
        self.active_model = None

    @staticmethod
    def _parse_response(data):
        parts = (data.get("candidates") or [{}])[0].get("content", {}).get("parts", [])
        text = "".join(p.get("text", "") for p in parts if not p.get("thought")).strip()
        if not text:
            raise ValueError("Gemini returned no text; response may be blocked.")
        return text

    async def _models(self, session):
        models = []
        params = {}
        while True:
            async with session.get(self.base_url, params=params) as response:
                if response.status != 200:
                    raise ValueError(f"Model discovery HTTP {response.status}. Check API key and network.")
                data = await response.json()
            for model in data.get("models", []):
                name = model.get("name", "").removeprefix("models/")
                if "generateContent" in model.get("supportedGenerationMethods", []) and re.fullmatch(r"gemini-[0-9.]+-flash(?:-lite)?(?:-[0-9]+)?", name):
                    models.append(name)
            token = data.get("nextPageToken")
            if not token:
                break
            params = {"pageToken": token}
        return sorted(set(models), key=lambda m: ("lite" in m, tuple(map(int, m.split("-")[1].split(".")))), reverse=True)

    async def generate_content(self, prompt, settings=None, instruction=""):
        settings = settings or {}
        contents = self.history + [{"role": "user", "parts": [{"text": prompt}]}]
        payload = {"contents": contents}
        if settings.get("generation_config"):
            payload["generationConfig"] = settings["generation_config"]
        if instruction:
            payload["systemInstruction"] = {"parts": [{"text": instruction}]}
        headers = {"x-goog-api-key": self.api_key}
        try:
            async with aiohttp.ClientSession(headers=headers, timeout=aiohttp.ClientTimeout(total=30)) as session:
                models = await self._models(session)
                preferred = self.active_model or self.model_id
                if preferred != "auto" and re.fullmatch(r"[a-zA-Z0-9._-]+", preferred):
                    models = [preferred] + [m for m in models if m != preferred]
                if not models:
                    raise ValueError("No compatible Flash models found. Check Google AI Studio model access.")
                failures = []
                for model in models[:5]:
                    for attempt in range(2):
                        try:
                            async with session.post(f"{self.base_url}/{model}:generateContent", json=payload) as response:
                                status = response.status
                                if status == 200:
                                    result = self._parse_response(await response.json())
                                    self.active_model = model
                                    self.history = (contents + [{"role": "model", "parts": [{"text": result}]}])[-20:]
                                    return result
                                if status in (401, 403):
                                    raise ValueError(f"Gemini HTTP {status}: check API key, permissions and region.")
                                if status == 400:
                                    raise ValueError("Gemini HTTP 400: invalid API key or request configuration.")
                                if status not in (404, 429, 500, 502, 503, 504):
                                    raise ValueError(f"Gemini HTTP {status}")
                                failures.append(f"{model}: HTTP {status}")
                                if status in (404, 429):
                                    break
                        except (aiohttp.ClientError, asyncio.TimeoutError):
                            failures.append(f"{model}: network timeout/error")
                        if attempt == 0:
                            await asyncio.sleep(1)
                raise ValueError("No model responded. " + "; ".join(failures) + ". Check quota and network.")
        except (aiohttp.ClientError, asyncio.TimeoutError):
            raise ValueError("Cannot reach Gemini API. Check internet, DNS and TLS.") from None
