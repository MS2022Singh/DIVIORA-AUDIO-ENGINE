import numpy as np
from scipy.signal import iirnotch, lfilter

def notch_filter(audio, samplerate, freq=50, q=30):

    b, a = iirnotch(
        freq,
        q,
        samplerate
    )

    return lfilter(b, a, audio, axis=0)