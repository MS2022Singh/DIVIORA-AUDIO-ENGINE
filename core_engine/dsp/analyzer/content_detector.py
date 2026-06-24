import numpy as np


def detect_content(audio):

    mono = np.mean(
        audio,
        axis=1
    )

    spectrum = np.abs(
        np.fft.rfft(mono)
    )

    low_energy = np.mean(
        spectrum[:50]
    )

    mid_energy = np.mean(
        spectrum[50:200]
    )

    high_energy = np.mean(
        spectrum[200:500]
    )

    result = {

        "bass_heavy": False,

        "dialogue_heavy": False,

        "bright": False
    }

    if low_energy > (
        mid_energy * 1.2
    ):
        result["bass_heavy"] = True

    if mid_energy > (
        low_energy * 1.2
    ):
        result["dialogue_heavy"] = True

    if high_energy > (
        mid_energy * 1.2
    ):
        result["bright"] = True

    return result