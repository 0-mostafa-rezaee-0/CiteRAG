import json
from dataclasses import replace

import httpx
import pytest

from citerag.generator import (
    OllamaGenerator,
    OpenAICompatibleGenerator,
    Source,
    build_generator,
    parse_model_output,
)

SOURCES = [Source(1, "d#0", "Plans", "Pricing", "Plus costs 4 US dollars per month.")]


def test_parse_model_output_handles_the_three_cases():
    assert parse_model_output("INSUFFICIENT_EVIDENCE").status == "insufficient"
    fp = parse_model_output("FALSE_PREMISE: There is no such app [1].")
    assert fp.status == "false_premise" and fp.text == "There is no such app [1]."
    assert parse_model_output("Plus costs $4 [1].").status == "answered"


def test_ollama_generator_sends_sources_and_parses_reply(settings):
    seen = {}

    def handler(request: httpx.Request) -> httpx.Response:
        seen["url"] = str(request.url)
        seen["body"] = json.loads(request.content)
        return httpx.Response(200, json={"message": {"content": "Plus costs 4 dollars a month [1]."}})

    client = httpx.Client(transport=httpx.MockTransport(handler))
    gen = OllamaGenerator(replace(settings, provider="ollama"), client)
    out = gen.generate("Plus price?", SOURCES)
    assert out.status == "answered"
    assert seen["url"].endswith("/api/chat")
    assert "[1] (Plans > Pricing)" in seen["body"]["messages"][1]["content"]


def test_openai_compatible_generator_uses_chat_completions(settings):
    def handler(request: httpx.Request) -> httpx.Response:
        assert request.url.path.endswith("/chat/completions")
        return httpx.Response(200, json={"choices": [{"message": {"content": "INSUFFICIENT_EVIDENCE"}}]})

    client = httpx.Client(transport=httpx.MockTransport(handler))
    cfg = replace(settings, provider="openai", base_url="https://example.test/v1")
    out = OpenAICompatibleGenerator(cfg, client).generate("?", SOURCES)
    assert out.status == "insufficient"


def test_build_generator_rejects_unknown_provider(settings):
    with pytest.raises(ValueError):
        build_generator(replace(settings, provider="nope"))
