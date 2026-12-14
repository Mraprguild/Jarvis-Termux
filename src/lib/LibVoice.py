import asyncio
import shutil

class LibVoice:
    @staticmethod
    async def _run(command, *args):
        if not shutil.which(command):
            raise RuntimeError("Install termux-api and the compatible Termux:API Android app.")
        process = await asyncio.create_subprocess_exec(command, *args, stdout=asyncio.subprocess.PIPE, stderr=asyncio.subprocess.PIPE)
        try:
            stdout, _ = await asyncio.wait_for(process.communicate(), 90)
        except (asyncio.TimeoutError, asyncio.CancelledError):
            if process.returncode is None:
                process.kill()
            await process.wait()
            raise
        if process.returncode:
            raise RuntimeError("Termux voice API failed; check Android permissions.")
        return stdout.decode(errors="replace").strip()

    @staticmethod
    async def say(msg):
        await LibVoice._run("termux-tts-speak", "--", msg)

    @staticmethod
    async def listen():
        return await LibVoice._run("termux-speech-to-text")
