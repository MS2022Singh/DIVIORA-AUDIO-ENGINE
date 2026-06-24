from scipy.signal import butter, lfilter

def lowpass_filter(data, cutoff, samplerate=48000):

    fs = samplerate

    nyquist = 0.5 * fs

    normal_cutoff = cutoff / nyquist

    b, a = butter(
        4,
        normal_cutoff,
        btype='low',
        analog=False
    )

    return lfilter(b, a, data)