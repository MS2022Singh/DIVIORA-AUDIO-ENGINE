import json
import os


SESSION_FILE = "session/last_session.json"


def save_session(settings):

    os.makedirs(
        "session",
        exist_ok=True
    )

    with open(
        SESSION_FILE,
        "w"
    ) as f:

        json.dump(
            settings,
            f,
            indent=4
        )


def load_session():

    if not os.path.exists(
        SESSION_FILE
    ):
        return None

    with open(
        SESSION_FILE,
        "r"
    ) as f:

        return json.load(f)