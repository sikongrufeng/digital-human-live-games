"""Stream three synthetic chat events to the live-games CLI."""
import json
import time

if __name__ == "__main__":
    for index, command in enumerate(("看极光", "看日出", "猜数")):
        if index:
            time.sleep(3)
        print(json.dumps({"user": f"guest-{index}", "text": command}), flush=True)
