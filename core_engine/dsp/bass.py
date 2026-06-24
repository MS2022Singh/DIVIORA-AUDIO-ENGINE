import numpy as np
from scipy.signal import butter, lfilter


# ==========================================
# LOWPASS FILTER
# ==========================================

def lowpass(audio, cutoff=120, fs=44100):

    nyq = 0.5 * fs
    normal_cutoff = cutoff / nyq

    b, a = butter(4, normal_cutoff, btype='low')

    return lfilter(b, a, audio, axis=0)


# ==========================================
# PSYCHOACOUSTIC BASS
# ==========================================

def psycho_bass(audio, amount=1.0):

    bass = lowpass(audio)

    # harmonic saturation
    harmonic = np.tanh(bass * amount)

    # mix
    enhanced = audio + (harmonic * 0.4)

    return enhanced