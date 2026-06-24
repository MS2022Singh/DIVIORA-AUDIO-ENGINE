import numpy as np
from scipy.signal import fftconvolve


def convolution_reverb(
    audio,
    impulse_response
):

    if impulse_response is None:
        return audio

    output = np.zeros_like(audio)

    for ch in range(audio.shape[1]):

        output[:, ch] = fftconvolve(
            audio[:, ch],
            impulse_response[:, ch]
            if impulse_response.ndim > 1
            else impulse_response,
            mode="same"
        )

    return np.clip(
        output,
        -1.0,
        1.0
    )