import numpy as np

from scipy.signal import firwin, lfilter


def fir_filter(
    audio,
    samplerate,
    cutoff=1000,
    taps=101,
    mode="lowpass"
):

    nyquist = samplerate * 0.5

    normalized = cutoff / nyquist

    if mode == "lowpass":

        coeffs = firwin(
            taps,
            normalized
        )

    elif mode == "highpass":

        coeffs = firwin(
            taps,
            normalized,
            pass_zero=False
        )

    else:

        return audio

    output = np.zeros_like(audio)

    for ch in range(audio.shape[1]):

        output[:, ch] = lfilter(
            coeffs,
            1.0,
            audio[:, ch]
        )

    return np.clip(
        output,
        -1.0,
        1.0
    )