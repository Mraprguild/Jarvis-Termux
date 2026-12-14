# MRAPRGUILD Jarvis-Termux v2.1.1

Python migration of [Amitminer/Jarvis-Termux](https://github.com/Amitminer/Jarvis-Termux), MIT licensed. Original PHP source remains in src and the previous PHP configuration is preserved in legacy-php.

## Termux installation

Install Termux and Termux:API from the same compatible distribution source. Grant microphone permission for voice mode.

```bash
pkg update
pkg install git
git clone -b dev https://github.com/Mraprguild/Jarvis-Termux.git
cd Jarvis-Termux
bash install.sh
nano .env
bash start.sh
```

Get a key from https://aistudio.google.com/apikey and set GEMINI_API_KEY in .env. Never commit this file. GEMINIAI_KEY is also accepted. Automatic model discovery selects a stable Flash model; set GEMINI_MODEL explicitly if your account requires another model. API quotas and charges depend on your Google project.

Choose 0 for voice or 1 for text. Type or say exit to quit. Voice failure falls back to text. Tamil and English responses are supported by Gemini; speech recognition and synthesis depend on installed Android language engines.

## Tests

```bash
PYTHONPATH=src .venv/bin/python -m unittest discover -s tests
```

Live API and Android voice testing require a real key and device. Original MIT LICENSE retained.

## v2.1.0
Automatic selection now prefers full Flash over Flash-Lite at the same version. Use GEMINI_MODEL=auto to discover available models.

Model fallback does not guarantee free-tier eligibility. Keep billing disabled if you require free-only usage.
