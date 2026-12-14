# Digital Human Live • Audience Games

A lightweight Python 3.10+ interaction module extracted from a local virtual livestream controller. It turns Chinese chat commands into spoken replies and overlay cards. It runs offline without model calls, platform credentials, or an avatar renderer.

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
