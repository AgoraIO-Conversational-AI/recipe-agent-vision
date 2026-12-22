import os, sys
sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", "src"))
import vision_config as cfg  # noqa: E402


def test_input_modalities():
    assert cfg.INPUT_MODALITIES == ["text", "image"]


def test_build_vision_instructions():
    instructions = cfg.build_vision_instructions()
    assert isinstance(instructions, str)
    assert "camera" in instructions.lower()


def _start_wire_body(monkeypatch, **start_kwargs):
    """Start the real Agent with the SDK transport mocked; return the session request body."""
    import asyncio
    import json

    import httpx

    bodies = []

    async def send(self, request, **kwargs):
        if request.method == "POST" and request.url.path.endswith("/sessions/ephemeral"):
            bodies.append(json.loads(request.content))
        return httpx.Response(
            201, json={"agent_session_id": "session-id", "create_ts": 1, "status": "starting"}, request=request
        )

    monkeypatch.setattr(httpx.AsyncClient, "send", send)
    sys.modules.pop("agent", None)
    import agent

    instance = agent.Agent()
    asyncio.run(instance.start("ch", 111, 222, **start_kwargs))
    (body,) = bodies
    return instance, body


def test_llm_receives_image_input_modality(fake_env, monkeypatch):
    _, body = _start_wire_body(monkeypatch)
    llm = body["agent"]["pipeline"]["llm"]
    assert llm["input_modalities"] == ["text", "image"]
    assert llm["vendor"] == "openai" and llm["model"] == "gpt-4o-mini"
    assert body["agent"]["instructions"] == cfg.build_vision_instructions()
