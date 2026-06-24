import numpy as np


def channel_mix(
    audio,
    amount=1.0
):

    if audio.shape[1] < 2:
        return audio

    left = audio[:, 0]
    right = audio[:, 1]

    mixed_left = (
        left * amount +
        right * (1.0 - amount)
    )

    mixed_right = (
        right * amount +
        left * (1.0 - amount)
    )

    return np.column_stack(
        (mixed_left, mixed_right)
    )