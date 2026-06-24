import numpy as np


def apply_delay(
    audio,
    samplerate,
    delay_ms=0,
    feedback=0.0
):

    if delay_ms <= 0:
        return audio

    delay_samples = int(
        samplerate * delay_ms / 1000
    )

    delayed = np.zeros_like(audio)

    if delay_samples < len(audio):

        delayed[delay_samples:] = (
            audio[:-delay_samples]
        )

    output = (
        audio +
        delayed * feedback
    )

    return np.clip(
        output,
        -1.0,
        1.0
    )