import numpy as np

def apply_delay(audio, depth=1.0, fs=44100):
    delay_l = int(0.003 * fs * depth)
    delay_r = int(0.007 * fs * depth)

    out = np.copy(audio)

    out[delay_l:, 0] += 0.4 * audio[:-delay_l, 0]
    out[delay_r:, 1] += 0.4 * audio[:-delay_r, 1]

    return out