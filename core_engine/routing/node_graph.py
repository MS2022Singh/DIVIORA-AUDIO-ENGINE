class DSPNode:

    def __init__(
        self,
        name,
        processor
    ):

        self.name = name

        self.processor = processor

        self.enabled = True

    def process(
        self,
        audio,
        settings
    ):

        if not self.enabled:
            return audio

        return self.processor(
            audio,
            settings
        )


class DSPGraph:

    def __init__(self):

        self.nodes = []

    def add_node(
        self,
        node
    ):

        self.nodes.append(node)

    def process(
        self,
        audio,
        settings
    ):

        for node in self.nodes:

            audio = node.process(
                audio,
                settings
            )

        return audio