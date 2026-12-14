from dataclasses import dataclass


@dataclass
class Decision:
    reply_text: str
    game_title: str = ""
    game_card: str = ""
    window: str = ""
