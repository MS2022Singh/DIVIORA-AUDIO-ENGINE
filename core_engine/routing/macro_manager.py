MACROS = {

    "Cinema": {

        "low_gain": 1.8,

        "side_boost": 1.5,

        "center_amount": 1.4,

        "saturation_drive": 1.3
    },

    "Music": {

        "low_gain": 1.2,

        "high_shelf_gain": 1.2,

        "side_boost": 1.3
    },

    "Dialogue": {

        "center_amount": 1.8,

        "high_shelf_gain": 1.1,

        "low_gain": 0.9
    }
}


def apply_macro(
    settings,
    name
):

    if name not in MACROS:
        return

    macro = MACROS[name]

    for key, value in macro.items():

        settings[key] = value