"""Contrato provider-neutral do `fec_sdk` exercitado através do MockAdapter.

O MockAdapter e o provider canônico de CI: sem rede, sem segredos, determinístico.
Ele valida o MESMO contrato (`Adapter.chat -> ChatResponse`) que os adapters
provider-especificos (openai/anthropic/ollama) precisam satisfazer — entao' um
regresse no formato de mensagem/tool/stop_reason aparece aqui antes de afetar
qualquer laboratorio offline.

Depende apenas de `pydantic` (models de Message/Tool) — nenhum SDK de LLM.
"""

from __future__ import annotations

import json

import pytest
import respx

from fec_sdk.adapters.base import ChatResponse
from fec_sdk.adapters.mock import MockAdapter
from fec_sdk.messages import Message, MessageRole, Tool, ToolCall, ToolResult


def _user(text: str) -> Message:
    return Message(role=MessageRole.USER, content=text)


# --- MockAdapter: modos de resolucao ---------------------------------------

def test_scripted_mode_returns_expected():
    mock = MockAdapter(scripted=[("ping", "pong")])
    resp = mock.chat([_user("ping me")])
    assert resp.content == "pong"
    assert resp.stop_reason == "end_turn"


def test_echo_fallback_when_no_script_or_recording():
    mock = MockAdapter()
    resp = mock.chat([_user("qualquer coisa")])
    assert resp.content == "[mock echo] qualquer coisa"


def test_scripted_matches_last_user_message_only():
    mock = MockAdapter(scripted=[("segundo", "achei")])
    msgs = [
        Message(role=MessageRole.SYSTEM, content="system"),
        _user("primeiro, nao casa"),
        Message(role=MessageRole.ASSISTANT, content="ok"),
        _user("agora o segundo"),
    ]
    assert mock.chat(msgs).content == "achei"


def test_recorded_dir_lookup_by_sha(tmp_path):
    msgs = [_user("pergunta registrada")]
    key = MockAdapter._cache_key(msgs)
    fixture = tmp_path / f"{key}.json"
    fixture.write_text(json.dumps({"content": "resposta gravada"}), encoding="utf-8")

    mock = MockAdapter(recorded_dir=tmp_path)
    resp = mock.chat(msgs)
    assert resp.content == "resposta gravada"


def test_recorded_dir_miss_falls_back_to_echo(tmp_path):
    mock = MockAdapter(recorded_dir=tmp_path)  # vazio
    assert mock.chat([_user("x")]).content == "[mock echo] x"


# --- shape e determinismo de ChatResponse -----------------------------------

def test_response_shape_and_model_id():
    mock = MockAdapter(model="mock@v42")
    assert mock.model_id() == "mock@v42"
    resp = mock.chat([_user("abcde")])
    assert isinstance(resp, ChatResponse)
    assert resp.model == "mock@v42"
    assert resp.tool_calls == []
    assert resp.raw.get("mock") is True


def test_token_accounting_is_deterministic():
    mock = MockAdapter(scripted=[("x", "y" * 20)])
    a = mock.chat([_user("x")])
    b = mock.chat([_user("x")])
    assert a.input_tokens == b.input_tokens
    assert a.output_tokens == b.output_tokens
    # formula documentada: input = soma(texto das msgs)//4, output = len(content)//4
    assert a.output_tokens == len("y" * 20) // 4
    assert a.input_tokens == 1 // 4  # "x" -> 1 char // 4 == 0


def test_no_network_calls_under_respx():
    mock = MockAdapter(scripted=[("ping", "pong")])
    with respx.mock():  # assert_all_mocked por default: qualquer httpx real falharia
        resp = mock.chat([_user("ping")])
    assert resp.content == "pong"


# --- models provider-neutral (pydantic) ------------------------------------

def test_message_is_frozen():
    m = _user("hi")
    with pytest.raises(Exception):  # pydantic v2: bloqueia mutacao em modelo frozen
        m.content = "tampered"  # type: ignore[misc]
    assert m.content == "hi"


def test_message_multimodal_content_roundtrip():
    m = Message(
        role=MessageRole.USER,
        content=[{"type": "text", "text": "olá"}, {"type": "image", "url": "img.png"}],
    )
    dumped = m.model_dump()
    assert dumped["role"] == "user"
    assert dumped["content"][0]["text"] == "olá"
    m2 = Message.model_validate(dumped)
    assert m2 == m


def test_message_role_values():
    assert {r.value for r in MessageRole} == {"system", "user", "assistant", "tool"}


def test_tool_name_pattern_enforced():
    Tool(name="web_search", description="busca", parameters={"type": "object", "properties": {}})
    with pytest.raises(Exception):  # nome invalido (maiuscula / com tracao)
        Tool(name="Web-Search", description="busca", parameters={})
    with pytest.raises(Exception):
        Tool(name="9lives", description="x", parameters={})


def test_toolcall_and_toolresult_fields():
    tc = ToolCall(id="call_1", name="web_search", arguments={"q": "fec"})
    assert tc.arguments["q"] == "fec"
    tr = ToolResult(tool_call_id="call_1", content={"n": 3}, is_error=False)
    assert tr.is_error is False


if __name__ == "__main__":
    raise SystemExit(pytest.main([__file__, "-v"]))
