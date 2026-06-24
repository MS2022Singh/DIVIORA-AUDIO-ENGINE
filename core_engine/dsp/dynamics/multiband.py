import numpy as np

from scipy.signal import butter, lfilter


def butter_filter(
    data,
    cutoff,
    fs,
    btype,
    order=2
):

    nyquist = 0.5 * fs

    normal_cutoff = cutoff / nyquist

    b, a = butter(
        order,
        normal_cutoff,
        btype=btype,
        analog=False
    )

    return lfilter(
        b,
        a,
        data,
        axis=0
    )


def split_bands(audio, samplerate):

    low = butter_filter(
        audio,
        200,
        samplerate,
        "low"
    )

    high = butter_filter(
        audio,
        4000,
        samplerate,
        "high"
    )

    band = butter_filter(
        audio,
        [200 / (0.5 * samplerate),
         4000 / (0.5 * samplerate)],
        samplerate,
        "band"
    )

    return low, band, high


def combine_bands(
    low,
    mid,
    high
):

    return np.clip(
        low + mid + high,
        -1.0,
        1.0
    )