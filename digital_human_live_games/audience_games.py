"""无需礼物即可参与的短回合互动。只保存限时的猜数进度。"""
from __future__ import annotations

import random
import re
import time
from collections import OrderedDict

from .schemas import Decision


QUIZ = {
    "月亮": ("月亮", "月亮会像太阳一样自己发光吗？", False, "我们看到的月光，是月面反射的阳光。"),
    "土星": ("土星", "土星环里有许多冰块吗？", True, "远看像丝带，近看是无数冰粒和碎块。"),
    "光年": ("光年", "光年是时间单位吗？", False, "光年是光在真空里走一年的距离。"),
}
WINDOWS = {
    "看极光": ("极光夜航", "aurora", "绿光从左边漫过来了。你看，像不像一条会呼吸的河？"),
    "看日出": ("轨道日出", "dawn", "我把舱灯调暗了。这缕金色的光，留给你。"),
    "回舱": ("观景舱", "cabin", "回来啦。窗边还是你的老位置，想拆一封信吗？"),
}
LETTERS = (
    "舷窗外刚刚亮起一片灯。你回家的那条路上，哪一盏最熟悉？",
    "我想把雨声装进信封。你那边下雨时，最先听见的是什么？",
    "今天的日落只够我眨几次眼。下回见到漂亮的晚霞，替我多看一会儿。",
    "我在星图上留了一颗没有名字的星。你想叫它什么？",
    "今晚的观景舱给你留了靠窗的位置。坐一会儿吧，安静也很好。",
    "如果能向昨天送去一句话，我想说，那件让你发愁的事，后来怎么样了？",
)


class AudienceGames:
    def __init__(self, rng=None):
        self.rng = rng or random.Random()
        self.rounds = OrderedDict()
        self.last = OrderedDict()
        self.quiz_topics = OrderedDict()

    def clear(self):
        self.rounds.clear()
        self.last.clear()
        self.quiz_topics.clear()

    @staticmethod
    def parse(text: str):
        key = text.strip()
        if key in WINDOWS or key in ("来信", "出题", "换题") or (key[:-1] in QUIZ and key[-1] in "对错"):
            return key, None, None
        chinese = re.fullmatch(r"猜数\s*([一二三四五六七八九十])", key)
        if chinese:
            key = "猜数" + str("一二三四五六七八九十".index(chinese[1]) + 1)
        guess = re.fullmatch(r"猜数\s*(10|[1-9])", key)
        hand = re.fullmatch(r"(?:猜拳|我出)\s*(石头|剪刀|布)", key)
        if not guess and not hand and key not in ("猜数", "今日颜色", "抛硬币"):
            return None
        return key, guess, hand

    def route(self, text: str, user: str, *, now=None):
        parsed = self.parse(text)
        if not parsed:
            return None, "no_match"
        key, guess, hand = parsed
        now = time.monotonic() if now is None else now
        if now - self.last.get(user, -10) < 2:
            return None, "cooldown"
        self.last[user] = now
        self.last.move_to_end(user)
        if len(self.last) > 512:
            self.last.popitem(last=False)
        window = ""
        if key in WINDOWS:
            title, window, card = WINDOWS[key]
            line = card
        elif key == "来信":
            title = "主播的回信"
            card = line = self.rng.choice(LETTERS)
        elif key in ("出题", "换题"):
            previous = self.quiz_topics.pop(user, None)
            topic = self.rng.choice([name for name in QUIZ if name != previous])
            self.quiz_topics[user] = topic
            if len(self.quiz_topics) > 512:
                self.quiz_topics.popitem(last=False)
            title, question, _, _ = QUIZ[topic]
            card = f"{question} 发{topic}对或{topic}错"
            line = f"{question} 发{topic}对，或者{topic}错。"
        elif key[:-1] in QUIZ:
            topic = key[:-1]
            title, _, answer, explanation = QUIZ[topic]
            verdict = "答对了" if (key[-1] == "对") == answer else "再想想"
            card = f"{verdict} · {explanation}"
            line = f"{verdict}。{explanation}"
        elif hand:
            choices = ("石头", "剪刀", "布")
            mine = self.rng.choice(choices)
            yours = hand[1]
            result = ("平局", "你赢了", "我赢了")[(choices.index(mine) - choices.index(yours)) % 3]
            title, card = "猜拳", f"你出{yours} · 我出{mine} · {result}"
            line = f"你出{yours}，我出{mine}。{result}！"
        elif key == "今日颜色":
            card, detail = self.rng.choice([
                ("海盐蓝", "去吹一会儿风吧"), ("柚子黄", "给自己切一盘水果吧"),
                ("薄荷绿", "看看窗外最远的那棵树"), ("晚霞粉", "给想念的人发个表情吧"),
                ("月光银", "睡前听一首喜欢的歌"),
            ])
            title, line = "今日颜色", f"抽到的是{card}，{detail}。"
        elif key == "抛硬币":
            title, card = "抛硬币", self.rng.choice(("正面", "反面"))
            line = f"硬币落下来了，是{card}！刚才你心里在期待哪一面？"
        else:
            title = "猜数字"
            saved = self.rounds.pop(user, None)
            if saved and saved[1] > now:
                target, expiry, left = saved
            else:
                target, expiry, left = self.rng.randint(1, 10), now + 90, 4
            if not guess:
                card = f"1 到 10 · 还可猜 {left} 次"
                line = "我想好了一个一到十的整数，发猜数加数字试试吧！"
            else:
                num = int(guess[1])
                left -= 1
                if num == target:
                    card, line, left = f"猜中了 · {target}", f"猜中了，就是{target}！", 0
                elif left == 0:
                    card, line = f"答案是 {target}", f"差一点点，答案是{target}。再来一局吗？"
                else:
                    hint = "大" if num > target else "小"
                    card = f"{num} 偏{hint} · 还可猜 {left} 次"
                    line = f"{num}猜{hint}了，还有{left}次机会。"
            if left:
                self.rounds[user] = (target, expiry, left)
                if len(self.rounds) > 256:
                    self.rounds.popitem(last=False)
        return Decision(reply_text=f"{user[:10]}，{line}", game_title=title, game_card=card, window=window), "hit"
