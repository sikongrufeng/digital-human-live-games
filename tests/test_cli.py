import json
import subprocess
import sys

from controller.__main__ import process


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
    output = subprocess.check_output([sys.executable, "-m", "controller"],
                                     input=stream, text=True)
    first, second = map(json.loads, output.splitlines())
    assert first["reply"]["window"] == "aurora"
    assert second == {"status": "no_match", "reply": None}
