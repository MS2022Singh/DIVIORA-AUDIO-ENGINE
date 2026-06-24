import numpy as np


def harmonic_exciter(audio, amount=0.3):

    # soft harmonic saturation
    excited = np.tanh(audio * (1.0 + amount * 3))

    # blend original + harmonics
    output = (
        audio * (1.0 - amount)
        + excited * amount
    )

    return output.astype(np.float32)