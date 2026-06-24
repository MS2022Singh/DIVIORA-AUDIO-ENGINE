import numpy as np
from scipy.signal import iirpeak, lfilter

# ==========================================
# PARAMETRIC EQ FILTER
# ==========================================

def parametric_eq(data, samplerate, freq, gain, q=1.0):

    # safety
    if gain == 1.0:
        return data

    # normalized frequency
    w0 = freq / (samplerate / 2)

    # avoid invalid values
    if w0 <= 0 or w0 >= 1:
        return data

    # filter
    b, a = iirpeak(w0, q)

    filtered = lfilter(b, a, data, axis=0)

    # gain blend
    output = data + ((gain - 1.0) * filtered)

    return output