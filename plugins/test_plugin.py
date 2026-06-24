import numpy as np


def process(
    audio,
    settings
):

    gain = 1.05

    return np.clip(
        audio * gain,
        -1.0,
        1.0
    )