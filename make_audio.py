import asyncio
import json
import re
from pathlib import Path
import edge_tts

VOICE = "en-US-AvaNeural"
RATE = "-6%"

ROOT = Path(__file__).parent
AUDIO_DIR = ROOT / "audio"


def parse_lesson_items(js_path: Path) -> list[str]:
    text = js_path.read_text(encoding="utf-8")
    matches = re.findall(r'\ben\s*:\s*("(?:\\.|[^"\\])*"|\'(?:\\.|[^\'\\])*\')', text)
    sentences = []
    for raw in matches:
        if raw.startswith('"'):
            sentences.append(json.loads(raw))
        else:
            inner = raw[1:-1].replace("\\'", "'").replace("\\\\", "\\")
            sentences.append(inner)
    return sentences


async def build_lesson_audio(js_path: Path) -> None:
    slug = js_path.stem
    out_dir = AUDIO_DIR / slug
    out_dir.mkdir(parents=True, exist_ok=True)

    sentences = parse_lesson_items(js_path)
    for idx, text in enumerate(sentences, start=1):
        mp3_path = out_dir / f"{idx:02d}.mp3"
        print(f"Generating {mp3_path.relative_to(ROOT)} -> {text}")
        tts = edge_tts.Communicate(text=text, voice=VOICE, rate=RATE)
        await tts.save(str(mp3_path))


async def main() -> None:
    lesson_files = sorted(
        p for p in ROOT.glob("*.js") if p.name != "lessons.js"
    )
    for js_path in lesson_files:
        await build_lesson_audio(js_path)
    print("Done.")


if __name__ == "__main__":
    asyncio.run(main())
