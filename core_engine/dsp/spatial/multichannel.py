import numpy as np


def create_virtual_center(
    audio,
    amount=1.0
):

    if audio.shape[1] < 2:
        return None

    center = (
        audio[:, 0] +
        audio[:, 1]
    ) * 0.5

    center *= amount

    return center


def create_virtual_surround(
    audio,
    amount=1.0
):

    if audio.shape[1] < 2:
        return None

    surround = (
        audio[:, 0] -
        audio[:, 1]
    ) * 0.5

    surround *= amount

    return surround


def create_lfe(
    audio,
    amount=1.0
):

    mono = np.mean(
        audio,
        axis=1
    )

    return mono * amount