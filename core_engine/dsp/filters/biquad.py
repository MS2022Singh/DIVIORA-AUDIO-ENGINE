import numpy as np

from scipy.signal import iirpeak, lfilter


def peaking_eq(
    audio,
    samplerate,
    freq=1000,
    q=1.0,
    gain=1.0
):

    b, a = iirpeak(
        freq,
        q,
        samplerate
    )

    filtered = lfilter(
        b,
        a,
        audio,
        axis=0
    )

    return np.clip(
        audio + filtered * (gain - 1.0),
        -1.0,
        1.0
    )