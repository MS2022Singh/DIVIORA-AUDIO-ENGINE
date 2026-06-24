import sounddevice as sd
import numpy as np
import time

from core_engine.dsp.eq import parametric_eq
from core_engine.dsp.bass import psycho_bass
from core_engine.dsp.limiter import limiter
from core_engine.dsp.exciter import harmonic_exciter
from core_engine.dsp.compressor import compressor

from core_engine.dsp.filters.hpf import highpass_filter
from core_engine.dsp.filters.lpf import lowpass_filter
from core_engine.dsp.filters.notch import notch_filter
from core_engine.dsp.filters.highshelf import high_shelf
from core_engine.dsp.filters.lowshelf import low_shelf
from core_engine.dsp.filters.biquad import peaking_eq
from core_engine.dsp.filters.fir import fir_filter

from core_engine.dsp.spatial.delay import apply_delay
from core_engine.dsp.spatial.channel_mixer import channel_mix
from core_engine.dsp.spatial.phase import (
    phase_invert,
    stereo_side_boost
)
from core_engine.dsp.spatial.routing_matrix import routing_matrix
from core_engine.dsp.spatial.convolution import convolution_reverb
from core_engine.dsp.spatial.ir_loader import load_ir

from core_engine.dsp.spatial.multichannel import (
    create_virtual_center,
    create_virtual_surround,
    create_lfe
)

from core_engine.dsp.dynamics.multiband import (
    split_bands,
    combine_bands
)

from core_engine.dsp.dynamics.transient import transient_shaper
from core_engine.dsp.dynamics.saturation import soft_saturation
from core_engine.dsp.dynamics.true_peak import true_peak_limiter
from core_engine.dsp.dynamics.loudness import loudness_normalize

from core_engine.dsp.analyzer.content_detector import detect_content

from core_engine.routing.chain_manager import get_chain

from core_engine.routing.plugin_manager import (
    load_plugins,
    process_plugins
)

from core_engine.routing.parallel_router import parallel_mix

from core_engine.routing.node_graph import DSPGraph

from core_engine.routing.default_nodes import (
    saturation_node,
    stereo_node
)

heartbeat_counter = 0
last_signal_time = time.time()

# =========================
# GLOBALS
# =========================

SAMPLERATE = 44100
CHANNELS = 2
FFT_SIZE = 512

settings = {

    "preamp": 1.0,
    "bass": 1.0,
    "clarity": 1.0,
    "width": 1.0,
    "depth": 1.0,
    "exciter": 0.3,
    "compression": 0.5,

    "frequency": 1000,
    "gain": 0.0,
    "q_factor": 1.0,

    "hpf_enabled": True,
    "lpf_enabled": True,
    "notch_enabled": False,

    "hpf_freq": 80,
    "lpf_freq": 12000,
    "notch_freq": 50,

    "high_shelf_gain": 0.0,
    "low_shelf_gain": 0.0,

    "delay_feedback": 0.3,
    "delay_mix": 0.3,
    "delay_time": 250,

    "reverb_mix": 0.2,
    "reverb_room": 0.5,

    "virtual_center": 1.0,
    "surround_amount": 1.0,
    "lfe_amount": 1.0,
    "stereo_side_boost": 1.0,

    "latency_mode": "Balanced",
    "buffer_size": 1024,

    # ================= SAFE DEFAULTS =================

    "eq": [0.0] * 8,

    "advanced_filter_freq": 1000,
    "advanced_filter_q": 1.0,
    "advanced_filter_gain": 0.0,

    "fir_enabled": False,
    "fir_cutoff": 1000,
    "fir_taps": 101,
    "fir_mode": "lowpass",

    "low_gain": 1.0,
    "mid_gain": 1.0,
    "high_gain": 1.0,

    "left_to_left": 1.0,
    "left_to_right": 0.0,
    "right_to_left": 0.0,
    "right_to_right": 1.0,

    "left_to_center": 0.0,
    "right_to_center": 0.0,

    "left_to_sub": 0.0,
    "right_to_sub": 0.0,

    "left_to_surround": 0.0,
    "right_to_surround": 0.0,

    "invert_left": False,
    "invert_right": False,

    "side_boost": 1.0,

    "center_amount": 1.0,

    "delay_ms": 0,
    "channel_mix": 1.0,

    "transient_attack": 1.0,
    "transient_sustain": 1.0,

    "saturation_drive": 1.0,

    "loudness_target": 0.2,
    "true_peak_threshold": 0.95,

    "parallel_enabled": False,
    "parallel_amount": 0.5,

    "processing_order": [
        "preamp",
        "filters",
        "eq",
        "limiter"
    ],

    "dsp_blocks": [],

}

running = False
stream = None

fft_callback = None

# =========================
# IR LOAD
# =========================

try:
    impulse_response = load_ir(
        "ir_profiles/theater.wav"
    )
except:
    impulse_response = None

# =========================
# DSP GRAPH
# =========================

dsp_graph = DSPGraph()

dsp_graph.add_node(
    saturation_node()
)

dsp_graph.add_node(
    stereo_node()
)

# =========================
# AUDIO METERS
# =========================

audio_levels = {
    "left": 0.0,
    "right": 0.0,
    "peak": 0.0,
    "clipping": False
}

# =========================
# PERFORMANCE
# =========================

performance_stats = {
    "cpu": 0.0,
    "latency": 0.0,
    "callback_time": 0.0,
    "signal_level": 0,
    "input_device": "Unknown",
    "output_device": "Unknown",
    "overload": False,
    "peak": 0.0,
    "clipping": False,
    "signal_status": "NO AUDIO",
}

# =========================
# VISUAL DATA
# =========================

visual_data = {
    "waveform": None,
    "spectrogram": None,
    "phase_points": None
}

# =========================
# CONTENT STATE
# =========================

content_state = {
    "bass_heavy": False,
    "dialogue_heavy": False,
    "bright": False
}

# =========================
# DEVICE DETECTION
# =========================

def get_devices():

    devices = sd.query_devices()

    input_id = None
    output_id = None

    print("\nAvailable Devices:\n")

    for i, dev in enumerate(devices):

        print(
            i,
            dev["name"],
            "(IN:",
            dev["max_input_channels"],
            ", OUT:",
            dev["max_output_channels"],
            ")"
        )

    for i, dev in enumerate(devices):

        name = dev["name"].lower()

        if (
            "cable output" in name and
            dev["max_input_channels"] > 0
        ):
            input_id = i

        if (
            "speaker" in name and
            dev["max_output_channels"] > 0
        ):
            output_id = i

    if input_id is None:
        raise Exception("VB Cable INPUT not found")

    if output_id is None:
        raise Exception("Speaker OUTPUT not found")

    return input_id, output_id

# =========================
# STEREO WIDTH
# =========================

def stereo_widen(audio, width=1.0):

    if len(audio.shape) < 2:
        return audio

    if audio.shape[1] < 2:
        return audio

    left = audio[:, 0]
    right = audio[:, 1]

    mid = (left + right) * 0.5
    side = (left - right) * 0.5

    side *= width

    new_left = mid + side
    new_right = mid - side

    return np.column_stack(
        (new_left, new_right)
    )

# =========================
# MAIN DSP PROCESS
# =========================

def process_audio(audio):

    global fft_callback
    global content_state
    global visual_data
    global audio_levels

    samplerate = SAMPLERATE

    chain = get_chain(settings)

    processing_order = settings.get(
        "processing_order",
        [
            "preamp",
            "filters",
            "eq",
            "compressor",
            "exciter",
            "width",
            "limiter"
         ]
    )

    try:

        global live_settings

        live_settings = {
            "Bass": settings.get(
                "bass",
                0
            ),
            "Clarity": settings.get(
                "clarity",
                0
            ),
            "Width": settings.get(
                "width",
                0
            ),
            "Compression": settings.get(
                "compression",
                0
            ),
            "Exciter": settings.get(
                "exciter",
                0
            )
         }

    except:
        pass

    try:

        global active_dsp_chain

        active_dsp_chain = []

        if settings["hpf_enabled"]:
            active_dsp_chain.append("HPF")

        if settings["lpf_enabled"]:
            active_dsp_chain.append("LPF")

        if settings["notch_enabled"]:
            active_dsp_chain.append("NOTCH")

        if settings["fir_enabled"]:
            active_dsp_chain.append("FIR")

        if "eq" in chain:
            active_dsp_chain.append("EQ")

        if "bass" in chain:
            active_dsp_chain.append("BASS")

        if "compressor" in chain:
            active_dsp_chain.append("COMP")

        if "exciter" in chain:
            active_dsp_chain.append("EXCITER")

        if "width" in chain:
            active_dsp_chain.append("SPATIAL")

    except:
        pass

    processing_order = settings.get(
        "processing_order",
        [
             "preamp",
             "filters",
             "eq",
             "compressor",
             "exciter",
             "width",
             "limiter"
        ]
    )

    # ================= PREAMP =================

    if (
        "preamp" in chain
        and
        "preamp" in processing_order
    ):

        audio *= settings["preamp"]

    
    # ================= FILTERS =================

    if (
        "filters" in chain
        and
        "filters" in processing_order
    ):

        if settings["hpf_enabled"]:

            audio = highpass_filter(
                audio,
                cutoff=settings["hpf_freq"],
                samplerate=samplerate
            )

        if settings["lpf_enabled"]:

            audio = lowpass_filter(
                audio,
                cutoff=settings["lpf_freq"],
                samplerate=samplerate
            )

        if settings["notch_enabled"]:

            audio = notch_filter(
                audio,
                SAMPLERATE,
                freq=settings["notch_freq"]
            )

        audio = high_shelf(
            audio,
            gain=settings.get("high_shelf_gain", 0.0)
        )

        audio = low_shelf(
            audio,
            gain=settings.get("low_shelf_gain", 0.0)
        )

    # ================= ADVANCED FILTER =================

    audio = peaking_eq(
        audio,
        SAMPLERATE,
        freq=settings["advanced_filter_freq"],
        q=settings["advanced_filter_q"],
        gain=settings["advanced_filter_gain"]
    )

    # ================= FIR =================

    if (
        "fir" in chain and
        settings["fir_enabled"]
    ):

        audio = fir_filter(
            audio,
            SAMPLERATE,
            cutoff=settings["fir_cutoff"],
            taps=settings["fir_taps"],
            mode=settings["fir_mode"]
        )

    # ================= EQ =================

    if (
        "eq" in chain
        and
        "eq" in processing_order
    ):

        eq_freqs = [
            60,
            120,
            250,
            500,
            1000,
            2000,
            4000,
            8000
        ]

        for i, freq in enumerate(eq_freqs):

            audio = parametric_eq(
                audio,
                SAMPLERATE,
                freq,
                settings["eq"][i],
                q=1.0
            )

    # ================= DYNAMIC DSP BLOCKS =================

    dsp_blocks = settings.get(
        "dsp_blocks",
        []
    )

    for block in dsp_blocks:

        try:

            if not block.get(
                "enabled",
                True
            ):
                continue

            filter_type = block.get(
                "type",
                "Peak"
            )

            freq = float(
                block.get(
                    "frequency",
                    1000
                )
            )

            gain = float(
                block.get(
                    "gain",
                    0.0
                )
            )

            q = float(
                block.get(
                    "q",
                    1.0
                )
            )

            # ================= PEAK =================

            if filter_type == "Peak":

                audio = peaking_eq(
                    audio,
                    SAMPLERATE,
                    freq=freq,
                    q=q,
                    gain=gain
                )

            # ================= HIGH SHELF =================

            elif filter_type == "High Shelf":

                audio = high_shelf(
                    audio,
                    gain=gain
                )

            # ================= LOW SHELF =================

            elif filter_type == "Low Shelf":

                audio = low_shelf(
                    audio,
                    gain=gain
                )

            # ================= HIGH PASS =================

            elif filter_type == "High Pass":

                audio = highpass_filter(
                    audio,
                    cutoff=freq,
                    samplerate=SAMPLERATE
                )

            # ================= LOW PASS =================

            elif filter_type == "Low Pass":

                audio = lowpass_filter(
                    audio,
                    cutoff=freq,
                    samplerate=SAMPLERATE
                )

            # ================= NOTCH =================

            elif filter_type == "Notch":

                audio = notch_filter(
                    audio,
                    SAMPLERATE,
                    freq=freq
                )

        except Exception as e:

            print(
                "DSP Block Error:",
                e
            )

    # ================= BASS =================

    if "bass" in chain:

        audio = psycho_bass(
            audio,
            amount=settings["bass"] * 4
        )

    # ================= CLARITY =================

    audio = parametric_eq(
        audio,
        SAMPLERATE,
        4000,
        settings["clarity"] * 8,
        q=1.2
    )

    # ================= MULTIBAND =================

    if "multiband" in chain:

        low, mid, high = split_bands(
            audio,
            SAMPLERATE
        )

        low *= settings["low_gain"]
        mid *= settings["mid_gain"]
        high *= settings["high_gain"]

        audio = combine_bands(
            low,
            mid,
            high
        )

    # ================= CONVOLUTION =================

    if "convolution" in chain:

        audio = convolution_reverb(
            audio,
            impulse_response
        )

    # ================= WIDTH =================

    if "width" in chain:

        audio = stereo_widen(
            audio,
            width=settings["width"]
        )

    # ================= ROUTING MATRIX =================

    audio = routing_matrix(
        audio,
        left_to_left=settings["left_to_left"],
        left_to_right=settings["left_to_right"],
        right_to_left=settings["right_to_left"],
        right_to_right=settings["right_to_right"]
    )

    # ================= PHASE =================

    audio = phase_invert(
        audio,
        invert_left=settings["invert_left"],
        invert_right=settings["invert_right"]
    )

    audio = stereo_side_boost(
        audio,
        amount=settings["side_boost"]
    )

    # ================= MULTICHANNEL =================

    center = create_virtual_center(
        audio,
        amount=settings["center_amount"]
    )

    surround = create_virtual_surround(
        audio,
        amount=settings["surround_amount"]
    )

    lfe = create_lfe(
        audio,
        amount=settings["lfe_amount"]
    )

    # ================= DELAY =================

    audio = apply_delay(
        audio,
        SAMPLERATE,
        delay_ms=settings["delay_ms"],
        feedback=settings["delay_feedback"]
    )

    # ================= CHANNEL MIX =================

    audio = channel_mix(
        audio,
        amount=settings["channel_mix"]
    )

    # ================= EXCITER =================

    if "exciter" in chain:

        audio = harmonic_exciter(
            audio,
            amount=settings["exciter"]
        )

    # ================= COMPRESSOR =================

    if "compressor" in chain:

        audio = compressor(
            audio,
            threshold=0.5,
            ratio=1.0 + settings["compression"] * 6,
            makeup_gain=1.0 + settings["compression"] * 0.5
        )

    # ================= TRANSIENT =================

    audio = transient_shaper(
        audio,
        attack=settings["transient_attack"],
        sustain=settings["transient_sustain"]
    )

    # ================= SATURATION =================

    audio = soft_saturation(
        audio,
        drive=settings["saturation_drive"]
    )

    # ================= LIMITER =================

    if (
        "limiter" in chain
        and
        "limiter" in processing_order
    ):

        audio = limiter(
            audio,
            threshold=0.85
        )

    # ================= LOUDNESS =================

    audio = loudness_normalize(
        audio,
        settings["loudness_target"]
    )

    # ================= TRUE PEAK =================

    audio = true_peak_limiter(
        audio,
        threshold=settings["true_peak_threshold"]
    )

    # ================= CONTENT DETECTION =================

    content_state = detect_content(audio)

    # ================= AUTO DSP =================

    settings["low_gain"] = (
        1.5 if content_state["bass_heavy"]
        else 1.0
    )

    settings["center_amount"] = (
        1.5 if content_state["dialogue_heavy"]
        else 1.0
    )

    settings["high_shelf_gain"] = (
        0.9 if content_state["bright"]
        else 1.0
    )

    # ================= PLUGINS =================

    audio = process_plugins(
        audio,
        settings
    )

    # ================= NODE GRAPH =================

    if (
        "parallel" in chain and
        settings["parallel_enabled"]
    ):

        dry = np.copy(audio)

        wet = dsp_graph.process(
            np.copy(audio),
            settings
        )

        audio = parallel_mix(
            dry,
            wet,
            amount=settings["parallel_amount"]
        )

    else:

        audio = dsp_graph.process(
            audio,
            settings
        )

    # ================= CLIP =================

    audio = np.clip(
        audio,
        -1.0,
        1.0
    )

    # ================= AUDIO LEVELS =================

    if audio.shape[1] >= 2:

        audio_levels["left"] = float(
            np.max(np.abs(audio[:, 0]))
        )

        audio_levels["right"] = float(
            np.max(np.abs(audio[:, 1]))
        )

    audio_levels["peak"] = float(
        np.max(np.abs(audio))
    )

    if (
        audio_levels["left"] < 0.005
        and
        audio_levels["right"] < 0.005
    ):

        try:

            global silence_counter

            silence_counter += 1

        except:
            silence_counter = 0

        if silence_counter % 500 == 0:

            try:
                log_tester(
                    "🔇 No Audio Signal"
                )
            except:
                pass

    else:

        silence_counter = 0

    audio_levels["clipping"] = (
        np.max(np.abs(audio)) >= 0.99
    )

    if audio_levels["clipping"]:

        try:
            print(
                "⚠️ AUDIO CLIPPING DETECTED"
            )

            log_tester(
                "⚠️ AUDIO CLIPPING DETECTED"
            )

        except:
            pass

    # ================= FFT =================

    if fft_callback is not None:

        mono = np.mean(audio, axis=1)

        windowed = mono * np.hanning(
            len(mono)
        )

        spectrum = np.abs(
            np.fft.rfft(
                windowed,
                n=FFT_SIZE
            )
        )

        fft_callback(spectrum)

    # ================= VISUAL DATA =================

    visual_data["waveform"] = (
        audio[:512, 0]
    )

    visual_data["spectrogram"] = np.abs(
        np.fft.rfft(
            audio[:1024, 0]
        )
    )

    if audio.shape[1] >= 2:

        visual_data["phase_points"] = (
            np.column_stack(
                (
                    audio[:512, 0],
                    audio[:512, 1]
                )
            )
        )

    try:
        dsp_blocks = settings.get(
            "dsp_blocks",
            []
        )

        for block in dsp_blocks:

            if not block.get(
                "enabled",
                True
            ):
                continue

            filter_type = block.get(
                "type",
                "Peak"
            )

            freq = float(
               block.get(
                   "frequency",
                   1000
               )
            )

            gain = float(
                block.get(
                    "gain",
                    0
                )
            )

            q = float(
                block.get(
                    "q",
                    1.0
                )
            )

            print(
                f"DSP ACTIVE → "
                f"{filter_type} | "
                f"F={freq} | "
                f"G={gain} | "
                f"Q={q}"
            )

    except Exception as e:
        print(
            f"DSP BLOCK ERROR: {e}"
        )

    return audio

# =========================
# AUDIO CALLBACK
# =========================

def audio_callback(
    indata,
    outdata,
    frames,
    callback_time,
    status
):

    global running
    global performance_stats

    start_time = time.time()

    if status:
        print("⚠️", status)

    try:

        if not running:

            outdata[:] = indata
            return

        processed = process_audio(
            indata.copy()
        )

        global dsp_counter

        try:
            dsp_counter += 1
        except:
            dsp_counter = 0

        if dsp_counter % 100 == 0:

            message = (
                f"DSP Processing Active | "
                f"Buffer={frames}"
            )

            print(message)

            try:
                log_tester(message)
            except:
                pass

        outdata[:] = processed

    except Exception as e:

        print("DSP Error:", e)

        outdata[:] = indata

    elapsed = time.time() - start_time

    try:

        signal_level = np.mean(
            np.abs(indata)
        )

        peak_level = np.max(
            np.abs(indata)
        )

        performance_stats[
            "peak"
        ] = float(
            peak_level
        )

        performance_stats[
            "signal_level"
        ] = float(signal_level)

    except:
        pass

    performance_stats["callback_time"] = elapsed

    global last_signal_time

    try:

        signal_level = float(
            np.mean(
                np.abs(indata)
            )
        )

        performance_stats[
            "signal_level"
        ] = signal_level

        if signal_level > 0.001:

            last_signal_time = (
                time.time()
            )

    except:
        pass

    performance_stats["latency"] = (
        elapsed * 1000
    )

    performance_stats["cpu"] = min(
        elapsed * 100,
        100
    )

    if performance_stats["overload"]:

        try:
            log_tester(
                "⚠️ DSP Overload Warning"
            )
        except:
            pass

# =========================
# MAIN RUN
# =========================

def run(ui_settings):

    global settings
    global stream
    global running

    running = True

    settings.update(ui_settings)

    # ================= LATENCY MODES =================

    if settings["latency_mode"] == "Ultra Low":

        settings["buffer_size"] = 256

    elif settings["latency_mode"] == "Balanced":

        settings["buffer_size"] = 1024

    elif settings["latency_mode"] == "Stable":

        settings["buffer_size"] = 2048

    # ================= LOAD PLUGINS =================

    load_plugins()

    # ================= DEVICES =================

    input_dev, output_dev = get_devices()

    print("\n🔥 Live Audio Engine Running...\n")

    try:

        performance_stats[
            "input_device"
        ] = str(input_dev)

        performance_stats[
            "output_device"
        ] = str(output_dev)

    except:
        pass

    stream = sd.Stream(

        device=(
            input_dev,
            output_dev
        ),

        samplerate=SAMPLERATE,

        channels=CHANNELS,

        callback=audio_callback,

        dtype="float32",

        latency="low",

        blocksize=settings[
            "buffer_size"
        ]
    )

    global heartbeat_counter

    try:
        heartbeat_counter += 1
    except:
        heartbeat_counter = 0

    last_signal_time = time.time()

    stream.start()

    while running:

        try:

            if (
                time.time()
                - last_signal_time
            ) > 3:

                performance_stats[
                    "signal_status"
                ] = "NO AUDIO"

            else:

                performance_stats[
                    "signal_status"
                ] = "AUDIO ACTIVE"

        except:
            pass

        sd.sleep(100)

    stop()

# =========================
# STOP ENGINE
# =========================

def stop():

    global running
    global stream

    running = False

    try:

        if stream is not None:

            stream.stop()
            stream.close()

            stream = None

    except Exception as e:

        print("Stop Error:", e)

    print("🛑 Audio Engine Stopped")

# =========================
# ENTRY
# =========================

if __name__ == "__main__":

    run({

        "bass": 1.0,
        "clarity": 1.0,
        "width": 1.0,
        "depth": 1.0,

        "preamp": 1.0,

        "eq": [0.0] * 8,

        "compression": 0.5,

        "exciter": 0.5,

        "delay_ms": 0,
        "delay_feedback": 0.0,

        "channel_mix": 1.0,

        "hpf_enabled": False,
        "hpf_freq": 40,

        "lpf_enabled": False,
        "lpf_freq": 18000,

        "notch_enabled": False,
        "notch_freq": 1000,

        "high_shelf_gain": 1.0,
        "low_shelf_gain": 1.0,

        "advanced_filter_freq": 1000,
        "advanced_filter_q": 1.0,
        "advanced_filter_gain": 1.0,

        "fir_enabled": False,
        "fir_cutoff": 1000,
        "fir_taps": 101,
        "fir_mode": "lowpass",

        "low_gain": 1.0,
        "mid_gain": 1.0,
        "high_gain": 1.0,

        "left_to_left": 1.0,
        "left_to_right": 0.0,
        "right_to_left": 0.0,
        "right_to_right": 1.0,

        "invert_left": False,
        "invert_right": False,

        "side_boost": 1.0,

        "center_amount": 1.0,
        "surround_amount": 1.0,
        "lfe_amount": 1.0,

        "transient_attack": 1.0,
        "transient_sustain": 1.0,

        "saturation_drive": 1.0,

        "loudness_target": 0.2,
        "true_peak_threshold": 0.95,

        "parallel_enabled": False,
        "parallel_amount": 0.5,

        "buffer_size": 1024,
        "latency_mode": "Balanced"
    })