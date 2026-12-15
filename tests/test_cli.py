import json
import subprocess
import sys

from digital_human_live_games.__main__ import process


def test_recover_from_invalid_events():
    items = ["bad", "null", "{}", '{"user":1,"text":"来信"}',
             json.dumps(dict(user="x"*65, text="猜数")),
             json.dumps(dict(user="甲", text="看日出"))]
    *errors, result = process(items)
    assert errors == [{"status": "invalid"}] * 5
    assert result["reply"]["window"] == "dawn"


def test_pipeline():
    events = [("甲", "看极光"), ("乙", "聊天")]
    stream = "".join(json.dumps(dict(user=u, text=t)) + "\n" for u, t in events)
    output = subprocess.check_output([sys.executable, "-m", "digital_human_live_games"],
                                     input=stream, text=True)
    first, second = map(json.loads, output.splitlines())
    assert first["reply"]["window"] == "aurora"
    assert second == {"status": "no_match", "reply": None}


def run_overlay(path, events):
    data = "".join(json.dumps(event) + "\n" for event in events)
    output = subprocess.check_output(
        [sys.executable, "-m", "digital_human_live_games", "--obs-text", str(path)],
        input=data, encoding="utf-8")
    return [json.loads(line)["status"] for line in output.splitlines()]


def test_overlay_excludes_viewer_and_preserves_last_hit(tmp_path):
    path = tmp_path / "直播.txt"
    viewer = "private"
    assert run_overlay(path, [
        dict(user=viewer, text="看极光"), dict(user=viewer, text="看日出"),
        {}, dict(user="B", text="普通消息")
    ]) == ["hit", "cooldown", "invalid", "no_match"]
    card = path.read_text(encoding="utf-8")
    assert card.startswith("极光夜航\n")
    assert viewer not in card
    assert list(tmp_path.iterdir()) == [path]


def test_overlay_replaces_existing_card(tmp_path):
    path = tmp_path / "card.txt"
    path.write_text("old", encoding="utf-8")
    assert run_overlay(path, [{}]) == ["invalid"]
    assert path.read_text() == "old"
    assert run_overlay(path, [dict(user="A", text="猜数")]) == ["hit"]
    assert path.read_text(encoding="utf-8") == "猜数字\n1 到 10 · 还可猜 4 次\n"


def test_bad_unicode_does_not_interrupt_stream():
    stream = (b'{"user":"\\ud800","text":"x"}\n'
              b'{"user":"x","text":"\xff"}\n'
              + json.dumps(dict(user="A", text="回舱")).encode() + b"\n")
    out = subprocess.check_output(
        [sys.executable, "-m", "digital_human_live_games"], input=stream)
    assert [json.loads(line)["status"] for line in out.splitlines()] == [
        "invalid", "invalid", "hit"]
