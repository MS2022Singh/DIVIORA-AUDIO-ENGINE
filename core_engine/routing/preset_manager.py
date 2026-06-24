import json


def save_preset(
    settings,
    path
):

    with open(
        path,
        "w"
    ) as f:

        json.dump(
            settings,
            f,
            indent=4
        )


def load_preset(path):

    with open(
        path,
        "r"
    ) as f:

        return json.load(f)