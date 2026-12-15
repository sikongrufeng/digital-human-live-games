"""Check the installed distribution outside the checkout, alongside a host controller."""
import json
import subprocess
import sys
import tempfile
from importlib.metadata import files
from pathlib import Path

with tempfile.TemporaryDirectory() as work:
    root = Path(work)
    (root / "controller.py").write_text("HOST = True\n", encoding="utf-8")
    assert not any(f.parts[0] == "controller" for f in files("digital-human-live-games"))
    subprocess.run([sys.executable, "-c",
                    "import controller; assert controller.HOST; "
                    "from digital_human_live_games.audience_games import AudienceGames"],
                   cwd=root, check=True)
    event = json.dumps({"user": "guest", "text": "看极光"}) + "\n"
    for cmd in (["live-games"], [sys.executable, "-m", "digital_human_live_games"]):
        out = subprocess.check_output([*cmd, "--obs-text", "card.txt"],
                                      input=event, encoding="utf-8", cwd=root)
        assert json.loads(out)["reply"]["window"] == "aurora"
        assert (root / "card.txt").read_text(encoding="utf-8").startswith("极光夜航\n")
