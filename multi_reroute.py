#
# Created with the help of Gemini IA
# Bao-Reroute
#

MAX_CHANNELS = 16


class AnyType(str):
    def __ne__(self, __value: object) -> bool:
        return False


ANY = AnyType("*")


class BaoReroute:
    @classmethod
    def INPUT_TYPES(cls):
        return {
            "required": {},
            "optional": {
                "input_1": (ANY,),
            },
        }

    RETURN_TYPES = tuple(ANY for _ in range(MAX_CHANNELS))
    RETURN_NAMES = tuple(f"output_{i}" for i in range(1, MAX_CHANNELS + 1))
    FUNCTION = "execute"
    CATEGORY = "Bao/utils"
    DESCRIPTION = (
        "Multi-channel reroute node that dynamically adds input/output pairs "
        "as slots are connected. Not compatible with list outputs/inputs."
    )

    def execute(self, **kwargs):
        results = [kwargs.get(f"input_{i}", None) for i in range(1, MAX_CHANNELS + 1)]
        return tuple(results)
