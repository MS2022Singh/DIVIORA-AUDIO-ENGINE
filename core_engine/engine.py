import numpy as np
from scipy.signal import iirpeak, lfilter

# ================= SETTINGS LINK =================
settings = {
    "bass": 1.0,
    "clarity": 1.0,
    "width": 1.0,
    "depth": 1.0,
    "eq": [
        1.0,  # 60
        1.0,  # 120
        1.0,  # 250
        1.0,  # 500
        1.0,  # 1000
        1.0,  # 2000
        1.0,  # 4000
        1.0   # 8000
    ]
}

# ================= FILTER DESIGN =================
def design_peaking_eq(freq, fs, gain, Q):
    """
    freq = center frequency
    gain = linear gain (NOT dB)
    Q = bandwidth
    """

    # convert gain to dB
    gain_db = 20 * np.log10(gain)

    # avoid log issues
    if gain <= 0:
        gain_db = -20

    b, a = iirpeak(freq / (fs / 2), Q)

    # scale filter (simple gain)
    b = b * (10 ** (gain_db / 20))

    return b, a


# ================= EQ PROCESS =================
def apply_eq(audio, fs):
    global settings

    freqs = [60, 120, 250, 500, 1000, 2000, 4000, 8000]

    for i, f in enumerate(freqs):
        gain = settings["eq"][i]

        # Q factor (can be UI controlled later)
        Q = 1.0

        b, a = design_peaking_eq(f, fs, gain, Q)
        audio = lfilter(b, a, audio, axis=0)

    return audio


# ================= MAIN PROCESS =================
def process(
    audio,
    fs=44100,
    bass=1.0,
    clarity=1.0,
    width=1.0,
    depth=1.0
):
    global settings

    # BASIC EFFECTS
    audio = audio * bass

    # CLARITY (simple high freq boost placeholder)
    audio = audio * clarity

    # WIDTH (stereo expand basic)
    if audio.ndim == 2:
        mid = (audio[:, 0] + audio[:, 1]) / 2
        side = (audio[:, 0] - audio[:, 1]) / 2

        side *= width

        audio[:, 0] = mid + side
        audio[:, 1] = mid - side

    # DEPTH PLACEHOLDER
    audio = audio * depth

    # APPLY EQ
    audio = apply_eq(audio, fs)

    return audio