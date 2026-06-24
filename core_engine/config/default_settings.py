DEFAULT_SETTINGS = {
    "notch_enabled": False,

    "processing_order": [
        "preamp",
        "filters",
        "eq",
        "spatial",
        "dynamics",
        "limiter",
        "plugins"
    ],

    "hpf_freq": 80,
    "lpf_freq": 12000,
    "notch_freq": 50,

    "preamp_gain": 1.0,
    "bass_boost": 1.0,
    "clarity": 1.0,
    "stereo_width": 1.0,
    "depth": 1.0,
    "exciter": 1.0,
    "compression": 1.0,

    "low_gain": 1.0,
    "mid_gain": 1.0,
    "high_gain": 1.0,

    "fir_enabled": False,
    "fir_cutoff": 1000,
    "fir_taps": 101,

    "virtual_center": 1.0,
    "surround_amount": 1.0,
    "stereo_expand": 1.0,
    "room_size": 1.0,
    "spatial_enabled": False,

    "left_to_left": 1.0,
    "left_to_right": 1.0,
    "right_to_left": 0.0,
    "right_to_right": 1.0,

    "harmonic_exciter": 1.0,
    "warmth": 1.0,
    "air": 1.0,
    "presence": 1.0,
    "psycho_bass": 1.0,
    "psycho_enabled": False,

    # DYNAMICS
    "threshold": -12.0,
    "ratio": 2.0,
    "attack": 20.0,
    "release": 120.0,
    "makeup_gain": 1.0,
    "limiter_ceiling": -1.0,
    "dynamics_enabled": False,

    # APO / OUTPUT
    "output_gain": 1.0,
    "headroom": 1.0,
    "clip_protection": True,

    # TESTER / ANALYZER
    "fft_enabled": False,
    "spectrum_speed": 1.0,

    # PROMPT / AI
    "prompt_strength": 1.0,
    "adaptive_mode": False,

    "threshold": -18.0,
    "ratio": 4.0,
    "attack": 10.0,
    "release": 120.0,
    "makeup_gain": 2.0,
    "limiter": 1.0,
    "soft_clip": 0.5,
    "adaptive_dynamics": 0.5,

    "harmonic_exciter": 1.0,
    "perceived_loudness": 1.0,
    "stereo_expand": 1.0,
    "air_detail": 1.0,
    "warmth": 1.0,
    "bass_perception": 1.0,
    "room_size": 1.0,
    "immersion": 1.0,

}