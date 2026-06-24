import numpy as np


def true_peak_limiter(
    audio,
    threshold=0.95
):

    peak = np.max(
        np.abs(audio)
    )

    if peak > threshold:

        gain = threshold / peak

        audio *= gain

    return np.clip(
        audio,
        -1.0,
        1.0
    )