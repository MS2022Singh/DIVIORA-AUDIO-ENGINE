DSP_CHAIN = [
    "preamp",
    "filters",
    "eq",
    "bass",
    "exciter",
    "compressor",
    "width",
    "limiter"
]


def get_chain(settings):

    if "processing_order" in settings:
        return settings["processing_order"]

    return DSP_CHAIN