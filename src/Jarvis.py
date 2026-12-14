import asyncio
from pathlib import Path
from dotenv import load_dotenv
from lib.LibVoice import LibVoice
from Manager.ChatManager import ChatManager

async def main():
    load_dotenv(Path(__file__).resolve().parents[1] / ".env")
    chat = ChatManager()
    print("MRAPRGUILD JARVIS v2.1.1 | [0] Voice [1] Text")
    mode = input("Mode: ").strip()
    while mode not in ("0", "1"):
        mode = input("Choose 0 or 1: ").strip()
    while True:
        if mode == "0":
            try:
                print("Listening...")
                question = await LibVoice.listen()
                if not question:
                    raise RuntimeError("No speech detected")
            except (RuntimeError, OSError, asyncio.TimeoutError) as exc:
                print(f"Voice unavailable: {exc}. Switching to text.")
                mode = "1"
                continue
        else:
            question = input("You: ").strip()
        if question.lower() in ("exit", "bye", "quit"):
            return
        if not question:
            continue
        try:
            answer = await chat.ask_gemini_ai(question)
            print("Jarvis:", answer)
            if mode == "0":
                try:
                    await LibVoice.say(answer)
                except (RuntimeError, OSError, asyncio.TimeoutError):
                    print("Speech output unavailable; switching to text.")
                    mode = "1"
        except (ValueError, RuntimeError) as exc:
            print("Error:", exc)

if __name__ == "__main__":
    try:
        asyncio.run(main())
    except (KeyboardInterrupt, EOFError):
        print("\nGoodbye!")
    except (ValueError, OSError) as exc:
        raise SystemExit(str(exc))
