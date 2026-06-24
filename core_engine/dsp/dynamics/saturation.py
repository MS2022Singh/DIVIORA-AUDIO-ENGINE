import numpy as np


def soft_saturation(
    audio,
    drive=1.0
):

    saturated = np.tanh(
        audio * drive
    )

    return np.clip(
        saturated,
        -1.0,
        1.0
    )