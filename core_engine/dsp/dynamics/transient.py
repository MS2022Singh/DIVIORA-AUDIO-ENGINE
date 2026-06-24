import numpy as np


def transient_shaper(
    audio,
    attack=1.0,
    sustain=1.0
):

    diff = np.diff(
        audio,
        axis=0,
        prepend=audio[:1]
    )

    attack_part = diff * attack

    sustain_part = (
        audio - diff
    ) * sustain

    output = (
        attack_part +
        sustain_part
    )

    return np.clip(
        output,
        -1.0,
        1.0
    )