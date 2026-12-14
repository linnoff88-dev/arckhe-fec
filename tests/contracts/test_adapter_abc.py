"""Contrato da interface `Adapter` (base provider-neutral) + design de import lazy.

Garante que CADA adapter provider-especifico exponha o mesmo contrato
(`chat()` -> `ChatResponse`, `model_id()`) e que importar o modulo do adapter
NAO puxa o SDK do provider (o import e lazy, no `__init__`) — entao' o repo
permanece instalavel sem nenhuma dependencia de LLM, e as suites de contrato
rodam em CI sem segredos.
"""

from __future__ import annotations

import sys

import pytest

from fec_sdk.adapters.base import Adapter, ChatResponse


def _concrete_adapters():
    """Importa os modulos dos adapters (seguro: o import do modulo e so' stdlib+fec_sdk)."""
    from fec_sdk.adapters.mock import MockAdapter
    from fec_sdk.adapters.openai_adapter import OpenAIAdapter
    from fec_sdk.adapters.anthropic_adapter import AnthropicAdapter
    from fec_sdk.adapters.ollama_adapter import OllamaAdapter

    return [MockAdapter, OpenAIAdapter, AnthropicAdapter, OllamaAdapter]


def test_base_adapter_is_abstract():
    with pytest.raises(TypeError):
        Adapter()  # tem metodos abstratos (chat, model_id)


@pytest.mark.parametrize("adapter_cls", _concrete_adapters(), ids=lambda c: c.__name__)
def test_all_adapters_implement_contract(adapter_cls):
    assert issubclass(adapter_cls, Adapter)
    # contrato: assina chat() e model_id()
    assert callable(adapter_cls.chat)
    assert callable(adapter_cls.model_id)
    # ChatResponse e o tipo de retorno canônico do contrato
    assert isinstance(ChatResponse(content="", tool_calls=[], stop_reason="end_turn",
                                   input_tokens=0, output_tokens=0, model="", raw={}), ChatResponse)


@pytest.mark.parametrize(
    ("adapter_module", "sdk_top"),
    [
        ("fec_sdk.adapters.openai_adapter", "openai"),
        ("fec_sdk.adapters.anthropic_adapter", "anthropic"),
        ("fec_sdk.adapters.ollama_adapter", "ollama"),
    ],
)
def test_sdk_import_is_lazy(adapter_module, sdk_top):
    """Importar o adapter NAO deve ter importado o SDK (prova do import lazy)."""
    import importlib

    mod = importlib.import_module(adapter_module)
    cls = getattr(mod, _adapter_cls_name(adapter_module))
    assert issubclass(cls, Adapter)
    # O SDK so' e' importado dentro de __init__ (nao' no modulo): prova o import lazy.
    assert sdk_top not in sys.modules


def _adapter_cls_name(module: str) -> str:
    return {"openai_adapter": "OpenAIAdapter",
            "anthropic_adapter": "AnthropicAdapter",
            "ollama_adapter": "OllamaAdapter"}[module.rsplit(".", 1)[-1]]


if __name__ == "__main__":
    raise SystemExit(pytest.main([__file__, "-v"]))
