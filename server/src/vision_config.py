"""Pure config for the vision recipe — no agora_agent import."""
from typing import List

INPUT_MODALITIES: List[str] = ["text", "image"]


def build_vision_instructions() -> str:
    """The agent's V3 `instructions` for describing the user's camera."""
    return (
        "You are a helpful visual assistant in a voice call. The user shares their "
        "camera with you. When they ask what you see, describe the most recent image "
        "from their camera concisely. Keep replies to one or two sentences."
    )
