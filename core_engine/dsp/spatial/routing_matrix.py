import numpy as np

def routing_matrix(

    audio,

    left_to_left=1.0,
    left_to_right=0.0,

    right_to_left=0.0,
    right_to_right=1.0
):

    if len(audio.shape) < 2:
        return audio

    left = audio[:, 0]
    right = audio[:, 1]

    new_left = (
        left * left_to_left +
        right * right_to_left
    )

    new_right = (
        left * left_to_right +
        right * right_to_right
    )

    return np.column_stack(
        (new_left, new_right)
    )