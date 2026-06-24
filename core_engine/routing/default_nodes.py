from core_engine.routing.node_graph import DSPNode

from core_engine.dsp.dynamics.saturation import (
    soft_saturation
)

from core_engine.dsp.spatial.phase import (
    stereo_side_boost
)


def saturation_node():

    return DSPNode(

        "Saturation",

        lambda audio, settings:

        soft_saturation(

            audio,

            drive=settings[
                "saturation_drive"
            ]
        )
    )


def stereo_node():

    return DSPNode(

        "Stereo",

        lambda audio, settings:

        stereo_side_boost(

            audio,

            amount=settings[
                "side_boost"
            ]
        )
    )