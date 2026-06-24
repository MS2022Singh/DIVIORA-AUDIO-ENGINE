import numpy as np


def parallel_mix(
    dry,
    wet,
    amount=0.5
):

    output = (

        dry * (1.0 - amount) +

        wet * amount
    )

    return np.clip(
        output,
        -1.0,
        1.0
    )