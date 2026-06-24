import os
import importlib.util


loaded_plugins = []


def load_plugins():

    global loaded_plugins

    loaded_plugins.clear()

    plugin_dir = "plugins"

    if not os.path.exists(
        plugin_dir
    ):
        return

    for file in os.listdir(
        plugin_dir
    ):

        if not file.endswith(".py"):
            continue

        path = os.path.join(
            plugin_dir,
            file
        )

        name = file[:-3]

        spec = importlib.util.spec_from_file_location(
            name,
            path
        )

        module = importlib.util.module_from_spec(
            spec
        )

        spec.loader.exec_module(
            module
        )

        if hasattr(
            module,
            "process"
        ):

            loaded_plugins.append(
                module
            )


def process_plugins(
    audio,
    settings
):

    global loaded_plugins

    for plugin in loaded_plugins:

        try:

            audio = plugin.process(
                audio,
                settings
            )

        except Exception as e:

            print(
                "Plugin Error:",
                e
            )

    return audio