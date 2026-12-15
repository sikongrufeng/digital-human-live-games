# Digital Human Live • Audience Games

A lightweight Python 3.10+ interaction module extracted from a local virtual livestream controller. It turns Chinese chat commands into spoken replies and overlay cards. It runs offline without model calls, platform credentials, or an avatar renderer.

## OBS quick start / 直播字幕快速接入

Use Python 3.10+ in a fresh virtual environment. Install from this checkout, then run the demo in a writable directory. The command replaces `card.txt` on each hit. Choose a dedicated output file.

请在独立虚拟环境中安装，避免与其他名为 controller 的模块冲突。在仓库根目录执行以下命令。请为字幕指定专用文件，每次命中会覆盖该文件。

```sh
python -m pip install .
echo '{"user":"A","text":"看极光"}' | live-games --obs-text card.txt
```

In OBS add a Text source, enable **Read from file** and select the generated UTF-8 file. Run `live-games --obs-text card.txt` interactively and paste one event per line to update the same source.

在 OBS 中添加文本源，启用“从文件读取”，选择生成的 card.txt。运行 `live-games --obs-text card.txt`，逐行输入下列模拟弹幕，观察字幕从「轨道日出」切换至「猜数字」。

```jsonl
{"user":"A","text":"看日出"}
{"user":"B","text":"猜数"}
```

The last card remains until replaced. Clear the file after the show. Only the title and card go to OBS. Standard output can include viewer names. Use pseudonyms and moderate input upstream.

字幕会保留最后一次命中内容，直播结束后请清空文件。标准输出可能含昵称，请使用化名并提前审核输入。参见 [参与开发与反馈](CONTRIBUTING.md)。

## Python API

```python
from controller.audience_games import AudienceGames

games = AudienceGames()
decision, status = games.route("猜数", "小满", now=0)
if status == "hit":
    print(decision.reply_text, decision.game_card)
```

Reuse one instance per stream. Pass a stable pseudonym for each participant. Only display a reply on a hit. Treat participant names as untrusted text and moderate the output before display or speech. Call games.clear() at the end of the stream.

支持猜数、猜拳、天文问答和切换观景窗。猜数每轮 90 秒、最多 4 次。仅包含互动逻辑，不附带直播平台、语音合成、人物素材或 OBS 配置。

Run the tests from this directory with `python -m pytest -q` after installing pytest.

## Try a stream locally

Run this from the repository root with Python 3.10 or newer. The timestamps simulate two viewers posting in the same second.

```sh
python3 - <<'PY'
from controller.audience_games import AudienceGames

games = AudienceGames()
for t, viewer, text in [(0, "甲", "猜数"), (0, "乙", "看极光"),
                         (1, "甲", "猜数三"), (2, "甲", "猜数三")]:
    reply, status = games.route(text, viewer, now=t)
    print(t, viewer, status, reply.game_card if reply else "")
PY
```

Both initial commands return `hit`. The first guess returns `cooldown` and consumes no attempt. The second guess gets a card. In production omit `now` to use the monotonic clock. Send `reply_text` to speech synthesis and `game_card` to the overlay. A nonempty `window` selects a scene. Leave `no_match` messages to the normal chat handler.

## State and limits

Use a single event loop or serialize calls to each instance. State lives in memory. Guessing rounds are capped at 256 viewers. Cooldowns and quiz topics each hold up to 512 viewers. Older entries can be evicted during bursts. Guessing rounds expire on the next interaction at or after 90 seconds. Call `clear()` between shows.

For bug reports, include the Python version, a minimal sequence of synthetic messages and timestamps, and the expected and actual statuses. Omit real viewer information and stream credentials.

## Connect a chat adapter over standard input

Run `python3 -m controller` from the repository root. Send one JSON object per line and read one JSON result per line. Keep the process running to preserve viewer state.

```sh
echo '{"user":"小满","text":"看极光"}' | python3 -m controller
```

Expect `status` to be `hit` and `reply.window` to be `aurora`. Each user pseudonym must be 1–64 characters and each message 1–512 characters. Blank strings and malformed events return `invalid` without ending the stream. Only render `hit` replies.
