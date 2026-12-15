import random

from digital_human_live_games.audience_games import AudienceGames


def test_guess_progress_expiry_and_users():
    g = AudienceGames(random.Random(1))
    g.route("猜数", "甲", now=0)
    assert g.rounds["甲"] == (3, 90, 4)
    assert g.route("猜数3", "甲", now=1)[1] == "cooldown"
    assert "偏小" in g.route("猜数1", "甲", now=2)[0].game_card
    assert "偏大" in g.route("猜数10", "甲", now=4)[0].game_card
    g.route("猜数", "乙", now=4)
    assert "猜中了" in g.route("猜数 3", "甲", now=6)[0].game_card
    assert list(g.rounds) == ["乙"]
    g.route("猜数", "乙", now=95)
    assert g.rounds["乙"][1:] == (185, 4)
    g.clear()
    assert not g.rounds and not g.last


def test_four_attempts_and_invalid_input():
    g = AudienceGames(random.Random(1))
    for text in ("猜数0", "猜数11", "不抛硬币", "我出门"):
        assert g.route(text, "甲") == (None, "no_match")
    for i in range(4):
        d, _ = g.route("猜数1", "甲", now=i*2)
    assert "答案是 3" in d.game_card and not g.rounds


def test_game_cards():
    g = AudienceGames(random.Random(1))
    assert "你赢了" in g.route("猜拳布", "甲")[0].game_card
    assert g.route("抛硬币", "乙")[0].game_card in ("正面", "反面")
    assert g.route("今日颜色", "丙")[0].game_title == "今日颜色"


def test_spoken_commands_and_quiz():
    games = AudienceGames(random.Random(1))
    assert "猜中了" in games.route("猜数三", "甲", now=0)[0].game_card
    assert games.parse("猜数十")[1][1] == "10"
    assert games.parse("猜数十一") is None
    title = games.route("出题", "甲", now=3)[0].game_title
    assert games.route("换题", "甲", now=6)[0].game_title != title
    for text in ("月亮错", "土星对", "光年错"):
        assert "答对了" in games.route(text, text)[0].game_card
    assert "再想想" in games.route("月亮对", "乙")[0].game_card


def test_letter_reply_matches_card():
    decision, status = AudienceGames().route("来信", "旅人")
    assert status == "hit" and decision.game_title == "主播的回信"
    assert decision.game_card in decision.reply_text


def test_window_requests_and_cooldown():
    g = AudienceGames()
    for i, (word, window) in enumerate([("看极光", "aurora"), ("看日出", "dawn"), ("回舱", "cabin")]):
        d, status = g.route(word, "旅人", now=i * 3)
        assert status == "hit" and d.window == window
        assert d.game_card in d.reply_text
        assert g.route(word, "旅人", now=i * 3 + 1)[1] == "cooldown"
    assert g.parse("我想看日出") is None


def test_capacity_evicts_oldest_viewer_and_clear_resets_quiz():
    games = AudienceGames(random.Random(7))
    for i in range(513):
        user = f"viewer{i}"
        games.route("猜数", user, now=0)
        games.route("出题", user, now=2)
    assert len(games.rounds) == 256
    assert len(games.last) == len(games.quiz_topics) == 512
    assert "viewer0" not in games.last
    assert "viewer256" not in games.rounds
    assert "viewer257" in games.rounds
    games.clear()
    assert not games.rounds and not games.last and not games.quiz_topics


def test_exact_expiry_restarts_round_and_unrelated_chat_is_ignored():
    games = AudienceGames(random.Random(1))
    games.route("猜数1", "甲", now=0)
    assert games.rounds["甲"][2] == 3
    assert games.route("路过", "甲", now=89) == (None, "no_match")
    assert games.route("猜数", "甲", now=90)[1] == "hit"
    assert games.rounds["甲"][1:] == (180, 4)
