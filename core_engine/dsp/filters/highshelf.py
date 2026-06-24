import numpy as np

def high_shelf(audio, gain=1.1):

    audio[:, 0] *= gain
    audio[:, 1] *= gain

    return np.clip(audio, -1.0, 1.0)