import sys
import os
sys.path.append(os.path.abspath(".."))

import numpy as np
from scipy.io import wavfile

import os
import sys

BASE_DIR = os.path.abspath(
    os.path.join(
        os.path.dirname(__file__),
        ".."
    )
)

sys.path.append(BASE_DIR)

# ✅ DSP ENGINE IMPORT
from core_engine.engine import process


def process_file(input_file, output_file, bass=1.0, clarity=1.0, width=1.0, depth=1.0):

    # 🎧 read audio
    rate, data = wavfile.read(input_file)

    # 🔁 convert to float
    data = data.astype(np.float32)

    # 🔊 normalize (avoid overflow)
    if np.max(np.abs(data)) != 0:
        data = data / np.max(np.abs(data))

    # 🎚 stereo check
    if len(data.shape) < 2:
        print("Mono file not supported")
        return

    # 🔥 APPLY DSP ENGINE (MAIN PART)
    output = process(
        data,
        bass=bass,
        clarity=clarity,
        width=width,
        depth=depth
    )

    # 🛑 clipping protection
    output = np.clip(output, -1.0, 1.0)

    # 💾 convert back to int16
    output = (output * 32767).astype(np.int16)

    # 💾 save
    wavfile.write(output_file, rate, output)

    print("Processing done →", output_file)


# ▶️ test run (manual)
if __name__ == "__main__":
    if not os.path.exists("input.wav"):
        print("No input.wav found")
    else:
        process_file(
            "input.wav",
            "output.wav",
            bass=1.2,
            clarity=1.1,
            width=1.3,
            depth=1.2
        )