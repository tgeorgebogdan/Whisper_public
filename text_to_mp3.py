#!/usr/bin/env python3
"""Convert text to an MP3 file using Microsoft Edge neural TTS (edge-tts)."""

from __future__ import annotations

import argparse
import asyncio
import sys
from pathlib import Path


DEFAULT_VOICE = "ro-RO-AlinaNeural"


def parse_args(argv: list[str] | None = None) -> argparse.Namespace:
    parser = argparse.ArgumentParser(
        description="Convert text to MP3 (text-to-speech).",
        formatter_class=argparse.ArgumentDefaultsHelpFormatter,
    )
    source = parser.add_mutually_exclusive_group(required=False)
    source.add_argument("text", nargs="?", help="Text to speak")
    source.add_argument(
        "-f",
        "--file",
        type=Path,
        help="Read text from a UTF-8 file instead of the command line",
    )
    parser.add_argument(
        "-o",
        "--output",
        type=Path,
        default=Path("output.mp3"),
        help="Output MP3 path",
    )
    parser.add_argument(
        "-v",
        "--voice",
        default=DEFAULT_VOICE,
        help='Voice name (e.g. "ro-RO-AlinaNeural", "en-US-JennyNeural")',
    )
    parser.add_argument(
        "--rate",
        default="+0%",
        help='Speaking rate, e.g. "+10%%" or "-20%%"',
    )
    parser.add_argument(
        "--pitch",
        default="+0Hz",
        help='Pitch adjustment, e.g. "+2Hz" or "-5Hz"',
    )
    parser.add_argument(
        "--list-voices",
        action="store_true",
        help="List available voices and exit (optionally filter with --voice as substring)",
    )
    args = parser.parse_args(argv)
    if not args.list_voices and args.text is None and args.file is None:
        parser.error("Provide text, --file, or --list-voices")
    return args


async def list_voices(filter_substr: str | None = None) -> None:
    import edge_tts

    voices = await edge_tts.list_voices()
    needle = (filter_substr or "").lower()
    for voice in sorted(voices, key=lambda v: v["ShortName"]):
        name = voice["ShortName"]
        locale = voice.get("Locale", "")
        gender = voice.get("Gender", "")
        if needle and needle not in name.lower() and needle not in locale.lower():
            continue
        print(f"{name}\t{locale}\t{gender}")


async def synthesize(
    text: str,
    output: Path,
    voice: str,
    rate: str,
    pitch: str,
) -> None:
    import edge_tts

    text = text.strip()
    if not text:
        raise SystemExit("No text to synthesize.")

    output.parent.mkdir(parents=True, exist_ok=True)
    communicate = edge_tts.Communicate(text, voice=voice, rate=rate, pitch=pitch)
    await communicate.save(str(output))


def main(argv: list[str] | None = None) -> None:
    args = parse_args(argv)

    try:
        import edge_tts  # noqa: F401
    except ImportError:
        raise SystemExit(
            "Missing dependency: edge-tts\n"
            "Install with: pip install edge-tts"
        ) from None

    if args.list_voices:
        filter_substr = None if args.voice == DEFAULT_VOICE else args.voice
        asyncio.run(list_voices(filter_substr))
        return

    if args.file is not None:
        if not args.file.is_file():
            raise SystemExit(f"File not found: {args.file}")
        text = args.file.read_text(encoding="utf-8")
    else:
        text = args.text or ""

    asyncio.run(
        synthesize(
            text=text,
            output=args.output,
            voice=args.voice,
            rate=args.rate,
            pitch=args.pitch,
        )
    )
    print(f"Wrote {args.output.resolve()}")


if __name__ == "__main__":
    main()
