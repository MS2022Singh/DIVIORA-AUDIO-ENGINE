import numpy as np

def loudness_normalize(audio, target=-14):

    target_lufs = target

    peak = np.max(np.abs(audio))

    if peak == 0:
        return audio

    gain = 10 ** (target_level / 20.0)

    return audio * gain / peak