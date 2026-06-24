import numpy as np

# ==========================================
# SIMPLE SAFE LIMITER
# ==========================================

def limiter(audio, threshold=0.85):

    audio = np.clip(audio, -threshold, threshold)

    # normalize
    audio = audio / threshold

    return audio