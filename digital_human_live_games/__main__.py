"""Read one JSON chat event per line and emit one result per event."""
import argparse
import json
from pathlib import Path
from tempfile import NamedTemporaryFile
import sys
from dataclasses import asdict

from .audience_games import AudienceGames


def process(lines):
    games = AudienceGames()
    for line in lines:
        try:
            event = json.loads(line)
            user, text = event["user"], event["text"]
            if not all(isinstance(v, str) and v.strip() for v in (user, text)):
                raise ValueError
            if len(user) > 64 or len(text) > 512:
                raise ValueError
            # JSON escapes can contain unpaired surrogates that break UTF-8 output.
            user.encode("utf-8")
            text.encode("utf-8")
        except (ValueError, KeyError, TypeError, RecursionError):
            yield {"status": "invalid"}
            continue
        reply, status = games.route(text, user)
        yield {"status": status, "reply": asdict(reply) if reply else None}


def write_card(path, reply):
    # Replace in the same directory so OBS never reads a partial card.
    with NamedTemporaryFile(dir=path.parent, delete=False) as stream:
        tmp = Path(stream.name)
    try:
        tmp.write_text(f"{reply['game_title']}\n{reply['game_card']}\n", encoding="utf-8")
        tmp.replace(path)
    finally:
        tmp.unlink(missing_ok=True)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--obs-text", type=Path, help="Replace this UTF-8 file on each hit")
    args = parser.parse_args()
    sys.stdin.reconfigure(encoding="utf-8", errors="surrogateescape")
    sys.stdout.reconfigure(encoding="utf-8")
    for result in process(sys.stdin):
        if args.obs_text and result["status"] == "hit":
            write_card(args.obs_text, result["reply"])
        print(json.dumps(result, ensure_ascii=False), flush=True)


if __name__ == "__main__":
    main()
