import numpy as np


def compressor(
    audio,
    threshold=0.5,
    ratio=4.0,
    makeup_gain=1.2
):

    # signal level
    level = np.abs(audio)

    # compression mask
    over = level > threshold

    compressed = np.copy(audio)

    compressed[over] = (
        np.sign(audio[over]) *
        (
            threshold +
            (level[over] - threshold) / ratio
        )
    )

    # makeup gain
    compressed *= makeup_gain

    # safety clip
    compressed = np.clip(
        compressed,
        -1.0,
        1.0
    )

    return compressed.astype(np.float32)