import soundfile as sf


def load_ir(path):

    ir, samplerate = sf.read(path)

    return ir