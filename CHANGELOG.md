# v0.2.0

- Breaking Python import change / 导入路径变更: use `from digital_human_live_games.audience_games import AudienceGames` or `python -m digital_human_live_games`. The package no longer installs a top-level `controller` module. The `live-games` CLI stays the same.
- Replay three synthetic events with `python examples/replay.py | live-games --obs-text card.txt` from an installed checkout. Use a dedicated output file.
- Reject invalid Unicode without dropping the next event. Verify installed CLI and module entry points in CI.
- [OBS 试用反馈 / Share your setup](https://github.com/sikongrufeng/digital-human-live-games/issues/new?template=field-report.md)

# v0.1.0

- Install the offline chat controller as a wheel with a `live-games` command.
- Feed one JSON event per line and optionally update an OBS text file on each hit.
- Keep the last card on invalid, unrelated or rate-limited messages. Viewer names stay out of the text file. JSON replies can contain viewer names.
