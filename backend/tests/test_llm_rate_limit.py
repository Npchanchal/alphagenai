"""Process-wide LLM rate limit (INTELLENS_LLM_RATE_PER_MIN)."""

import pytest

from app.services import llm_client


class FakeClock:
    def __init__(self) -> None:
        self.now = 1000.0
        self.slept: list = []

    def __call__(self) -> float:
        return self.now

    def sleep(self, seconds: float) -> None:
        self.slept.append(seconds)
        self.now += seconds


@pytest.fixture
def clock(monkeypatch):
    monkeypatch.setenv("INTELLENS_LLM_RATE_PER_MIN", "4")
    llm_client.reset_rate_limit()
    yield FakeClock()
    llm_client.reset_rate_limit()


def _acquire(clock, wait=True):
    llm_client._acquire_slot(wait=wait, clock=clock, sleep=clock.sleep)


def test_four_calls_pass_then_fifth_waits_for_oldest_to_age_out(clock):
    for _ in range(4):
        _acquire(clock)
        clock.now += 5
    assert clock.slept == []
    _acquire(clock)
    assert clock.slept == [pytest.approx(40.0)]


def test_interactive_call_fails_fast_when_full(clock):
    for _ in range(4):
        _acquire(clock)
    with pytest.raises(llm_client.LLMRateLimited):
        _acquire(clock, wait=False)
    assert clock.slept == []


def test_window_frees_after_a_minute(clock):
    for _ in range(4):
        _acquire(clock)
    clock.now += 60
    _acquire(clock, wait=False)
    assert clock.slept == []


def test_zero_disables_limit(clock, monkeypatch):
    monkeypatch.setenv("INTELLENS_LLM_RATE_PER_MIN", "0")
    for _ in range(50):
        _acquire(clock, wait=False)


def test_post_json_counts_against_limit(clock, monkeypatch):
    monkeypatch.setenv("INTELLENS_LLM_API_KEY", "k")
    for _ in range(4):
        llm_client._acquire_slot(wait=False)
    with pytest.raises(llm_client.LLMRateLimited):
        llm_client._post_json("/chat/completions", {}, wait=False)


def test_research_rewrite_falls_back_when_limited(clock, monkeypatch):
    monkeypatch.setenv("INTELLENS_LLM_API_KEY", "k")
    for _ in range(4):
        llm_client._acquire_slot(wait=False)
    with pytest.raises(llm_client.LLMRateLimited):
        llm_client.rewrite_cite_only_answer("q", ["snippet"])


def _capture_post(monkeypatch, reply):
    sent = []
    monkeypatch.setattr(llm_client, "_post_json", lambda path, payload, **kw: sent.append(payload) or reply)
    return sent


GEMINI = "https://generativelanguage.googleapis.com/v1beta/openai"


def test_gemini_gets_reasoning_headroom_unless_low(monkeypatch):
    monkeypatch.setenv("INTELLENS_LLM_BASE_URL", GEMINI)
    sent = _capture_post(monkeypatch, {"choices": [{"message": {"content": "ok"}, "finish_reason": "stop"}]})
    llm_client.chat_completion([{"role": "user", "content": "x"}], max_tokens=800)
    llm_client.chat_completion([{"role": "user", "content": "x"}], max_tokens=400, reasoning="low")
    assert sent[0]["max_tokens"] == 800 + llm_client.GEMINI_THINKING_HEADROOM
    assert sent[1]["max_tokens"] == 400 and sent[1]["reasoning_effort"] == "low"


def test_gemini_service_tier_sent_only_when_asked(monkeypatch):
    monkeypatch.setenv("INTELLENS_LLM_BASE_URL", GEMINI)
    sent = _capture_post(monkeypatch, {"choices": [{"message": {"content": "ok"}, "finish_reason": "stop"}]})
    llm_client.chat_completion([{"role": "user", "content": "x"}], reasoning="low", service_tier="flex")
    llm_client.chat_completion([{"role": "user", "content": "x"}], reasoning="low")
    assert sent[0]["service_tier"] == "flex" and "service_tier" not in sent[1]


def test_openai_payload_unchanged(monkeypatch):
    monkeypatch.setenv("INTELLENS_LLM_BASE_URL", "https://api.openai.com/v1")
    sent = _capture_post(monkeypatch, {"choices": [{"message": {"content": "ok"}}]})
    llm_client.chat_completion([{"role": "user", "content": "x"}], max_tokens=800, reasoning="low")
    assert sent[0]["max_tokens"] == 800 and "reasoning_effort" not in sent[0]


def test_cut_off_answer_raises(monkeypatch):
    _capture_post(monkeypatch, {"choices": [{"message": {"content": "[{\"metric\""}, "finish_reason": "length"}]})
    with pytest.raises(RuntimeError):
        llm_client.chat_completion([{"role": "user", "content": "x"}])


def test_openai_usage_recorded(monkeypatch):
    monkeypatch.setenv("INTELLENS_LLM_BASE_URL", "https://api.openai.com/v1")
    _capture_post(monkeypatch, {"choices": [{"message": {"content": "ok"}}], "usage": {"prompt_tokens": 9, "completion_tokens": 2}})
    llm_client.chat_completion([{"role": "user", "content": "x"}])
    assert llm_client.last_usage() == {"input": 9, "output": 2}


class FakeBedrock:
    def __init__(self, reply=None, error=None):
        self.sent = []
        self.reply = reply
        self.error = error

    def converse(self, **request):
        self.sent.append(request)
        if self.error:
            raise self.error
        return self.reply


def _bedrock(monkeypatch, **kw):
    monkeypatch.setenv("INTELLENS_LLM_PROVIDER", "bedrock")
    monkeypatch.setenv("INTELLENS_LLM_MODEL", "openai.gpt-oss-120b-1:0")
    monkeypatch.delenv("AWS_BEARER_TOKEN_BEDROCK", raising=False)
    monkeypatch.delenv("INTELLENS_BEDROCK_API_KEY", raising=False)
    monkeypatch.setattr(llm_client, "bedrock_api_key", lambda: None)
    fake = FakeBedrock(**kw)
    monkeypatch.setattr(llm_client, "_bedrock", lambda timeout: fake)
    monkeypatch.setattr(llm_client, "_post_json", lambda *a, **k: pytest.fail("HTTP path used under bedrock"))
    monkeypatch.setattr(llm_client, "_bedrock_bearer_chat", lambda **a: pytest.fail("bearer path used under fake bedrock"))
    return fake


def _converse_reply(content, stop="end_turn"):
    return {"output": {"message": {"content": content}}, "stopReason": stop, "usage": {"inputTokens": 50, "outputTokens": 7}}


def test_bedrock_converse_request_and_answer(monkeypatch):
    fake = _bedrock(monkeypatch, reply=_converse_reply([{"reasoningContent": {"reasoningText": {"text": "hmm"}}}, {"text": " ok "}]))
    assert llm_client.llm_configured() and not llm_client.is_gemini()
    out = llm_client.chat_completion(
        [{"role": "system", "content": "s"}, {"role": "user", "content": "u"}], max_tokens=300, reasoning="low", service_tier="flex"
    )
    assert out == "ok"
    req = fake.sent[0]
    assert req["system"] == [{"text": "s"}]
    assert req["messages"] == [{"role": "user", "content": [{"text": "u"}]}]
    assert req["inferenceConfig"]["maxTokens"] == 300
    assert req["additionalModelRequestFields"] == {"reasoning_effort": "low"}
    assert req["serviceTier"] == {"type": "flex"}
    assert llm_client.last_usage() == {"input": 50, "output": 7}


def test_bedrock_cut_off_and_throttle_read_like_http(monkeypatch):
    from botocore.exceptions import ClientError

    _bedrock(monkeypatch, reply=_converse_reply([{"text": "[{"}], stop="max_tokens"))
    with pytest.raises(RuntimeError, match="cut off"):
        llm_client.chat_completion([{"role": "user", "content": "x"}])
    throttled = ClientError({"Error": {"Code": "ThrottlingException", "Message": "slow down"}}, "Converse")
    _bedrock(monkeypatch, error=throttled)
    with pytest.raises(RuntimeError, match="LLM HTTP 429"):
        llm_client.chat_completion([{"role": "user", "content": "x"}])


def test_bedrock_has_no_web_search(monkeypatch):
    _bedrock(monkeypatch)
    assert llm_client.web_search_links("infosys investor relations") == []


def test_titan_embeddings_use_the_runtime_key(monkeypatch):
    monkeypatch.setenv("AWS_BEARER_TOKEN_BEDROCK", "runtime-key")
    monkeypatch.setenv("INTELLENS_EMBED_MODEL", "amazon.titan-embed-text-v2:0")
    monkeypatch.setenv("INTELLENS_BEDROCK_REGION", "ap-south-1")
    sent = []

    def fake(url, payload, key, timeout):
        sent.append((url, payload, key))
        return {"embedding": [0.1, 0.2]}

    monkeypatch.setattr(llm_client, "_bedrock_bearer_post", fake)
    assert llm_client.embed_texts(["filing text"]) == [[0.1, 0.2]]
    assert sent[0][2] == "runtime-key"
    assert sent[0][0].endswith("/model/amazon.titan-embed-text-v2%3A0/invoke")
    assert sent[0][1]["dimensions"] == 1024


def test_disclosure_model_uses_the_runtime_key_and_keeps_the_answer_text(monkeypatch):
    monkeypatch.setenv("AWS_BEARER_TOKEN_BEDROCK", "runtime-key")
    monkeypatch.setenv("INTELLENS_BEDROCK_REGION", "ap-south-1")
    captured = {}

    def fake(url, payload, key, timeout):
        captured["url"] = url
        captured["payload"] = payload
        captured["key"] = key
        captured["timeout"] = timeout
        return {
            "output": {"message": {"content": [
                {"reasoningContent": {"reasoningText": {"text": "think"}}},
                {"text": " ok "},
            ]}},
            "stopReason": "end_turn",
            "usage": {"inputTokens": 3, "outputTokens": 4},
        }

    monkeypatch.setattr(llm_client, "_bedrock_bearer_post", fake)
    monkeypatch.setattr(llm_client, "_bedrock", lambda timeout: (_ for _ in ()).throw(AssertionError("IAM client used")))
    out = llm_client.chat_completion(
        [{"role": "system", "content": "s"}, {"role": "user", "content": "u"}],
        max_tokens=300,
        reasoning="low",
        service_tier="flex",
        bedrock_model="openai.gpt-oss-120b-1:0",
    )
    assert out == "ok"
    assert captured["key"] == "runtime-key"
    assert captured["url"] == (
        "https://bedrock-runtime.ap-south-1.amazonaws.com"
        "/model/openai.gpt-oss-120b-1%3A0/converse"
    )
    assert "modelId" not in captured["payload"]
    assert captured["payload"]["serviceTier"] == {"type": "flex"}
    assert captured["payload"]["additionalModelRequestFields"] == {"reasoning_effort": "low"}
    assert llm_client.last_usage() == {"input": 3, "output": 4}


def test_disclosure_model_falls_back_to_task_role_when_no_runtime_key(monkeypatch):
    monkeypatch.delenv("AWS_BEARER_TOKEN_BEDROCK", raising=False)
    monkeypatch.delenv("INTELLENS_BEDROCK_API_KEY", raising=False)
    monkeypatch.setenv("INTELLENS_BEDROCK_REGION", "ap-south-1")
    sent = {}

    class FakeClient:
        def converse(self, **kwargs):
            sent.update(kwargs)
            return {
                "output": {"message": {"content": [{"text": "ok"}]}},
                "stopReason": "end_turn",
                "usage": {"inputTokens": 2, "outputTokens": 1},
            }

    monkeypatch.setattr(llm_client, "_bedrock", lambda timeout: FakeClient())
    out = llm_client.chat_completion(
        [{"role": "user", "content": "u"}],
        bedrock_model="openai.gpt-oss-120b-1:0",
    )
    assert out == "ok"
    assert sent["modelId"] == "openai.gpt-oss-120b-1:0"


def test_extract_drops_unknown_metrics_and_keeps_the_rest(monkeypatch):
    reply = (
        '[{"metric": "capex_guidance", "guided_value": 26000, "quote_span": "capex of INR26,000 crore"},'
        ' {"metric": "psp_capacity_commissioned_mw", "guided_value": 1000, "quote_span": "1,000 MW"}]'
    )
    sent = _capture_post(monkeypatch, {"choices": [{"message": {"content": reply}, "finish_reason": "stop"}]})
    rows = llm_client.extract_guidance_via_llm("t", company_id="ntpc", period="FY26", source_ref="u")
    assert [r["metric"] for r in rows] == ["capex_guidance"]
    assert rows[0]["guided_value"] == 26000.0
    prompt = sent[0]["messages"][0]["content"]
    assert "capex_guidance [inr_cr]" in prompt and "{metric_ids}" not in prompt
