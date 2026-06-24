import numpy as np


def phase_invert(
    audio,
    invert_left=False,
    invert_right=False
):

    output = np.copy(audio)

    if invert_left:
        output[:, 0] *= -1

    if invert_right:
        output[:, 1] *= -1

    return output


def stereo_side_boost(
    audio,
    amount=1.0
):

    if audio.shape[1] < 2:
        return audio

    left = audio[:, 0]
    right = audio[:, 1]

    mid = (
        left + right
    ) * 0.5

    side = (
        left - right
    ) * 0.5

    side *= amount

    new_left = mid + side
    new_right = mid - side

    return np.column_stack(
        (new_left, new_right)
    )