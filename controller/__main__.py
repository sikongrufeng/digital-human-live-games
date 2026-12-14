"""Read one JSON chat event per line and emit one result per event."""
import json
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
        except (ValueError, KeyError, TypeError, RecursionError):
            yield {"status": "invalid"}
            continue
        reply, status = games.route(text, user)
        yield {"status": status, "reply": asdict(reply) if reply else None}


if __name__ == "__main__":
    for result in process(sys.stdin):
        print(json.dumps(result, ensure_ascii=False), flush=True)
