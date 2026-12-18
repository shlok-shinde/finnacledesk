"""Extra tests for Module 1 that the locked test file does not cover."""
import logging
import time
from types import SimpleNamespace
import pytest
from google import genai
from gemini_client import call_gemini, GeminiAPIError


class FakeClientForExtra:
    """Test double for genai.Client, used by the extra tests."""
    plan = []
    calls = []
    
    def __init__(self, api_key=None, **kwargs):
        self.models = self
    
    def generate_content(self, model=None, contents=None, config=None, **kwargs):
        FakeClientForExtra.calls.append({"model": model, "contents": contents, "config": config})
        step = FakeClientForExtra.plan.pop(0) if FakeClientForExtra.plan else "ok"
        
        if step == "no_usage":
            # Return response without usage_metadata
            return SimpleNamespace(text="Hello", usage_metadata=None)
        elif step != "ok":
            # Raise the exception in the plan
            raise step
        
        # Normal successful response
        usage = SimpleNamespace(
            prompt_token_count=12,
            candidates_token_count=5,
            total_token_count=17
        )
        return SimpleNamespace(text="Hello from Gemini.", usage_metadata=usage)


@pytest.fixture
def fake_gemini_extra(monkeypatch):
    """Fixture that installs FakeClientForExtra and returns a plan setter."""
    monkeypatch.setenv("GEMINI_API_KEY", "test-key-not-real")
    monkeypatch.setattr(genai, "Client", FakeClientForExtra)
    FakeClientForExtra.calls = []
    
    def install(*plan):
        FakeClientForExtra.plan = list(plan)
        return FakeClientForExtra
    
    return install


def test_duration_includes_retry_waits(fake_gemini_extra):
    """Duration should include the time spent waiting between retry attempts."""
    # Plan: fail once (triggering a ~1s wait), then succeed
    client = fake_gemini_extra(RuntimeError("503 overload"), "ok")
    
    start = time.perf_counter()
    result = call_gemini("Hi", "Be brief.")
    elapsed = time.perf_counter() - start
    
    # The returned duration should be at least 1 second (the first exponential wait)
    assert result["duration"] >= 1.0, (
        f"Expected duration >= 1.0s to include retry wait, got {result['duration']:.2f}s"
    )
    # Also verify it's close to the actual elapsed time
    assert abs(result["duration"] - elapsed) < 0.1, (
        "Duration should match actual elapsed time"
    )
    assert len(client.calls) == 2, "Expected 2 calls (1 failure + 1 success)"


def test_missing_usage_metadata_is_retried(fake_gemini_extra):
    """If usage_metadata is missing, treat it as a failed attempt and retry."""
    # Plan: return response with no usage_metadata three times
    client = fake_gemini_extra("no_usage", "no_usage", "no_usage")
    
    with pytest.raises(GeminiAPIError) as exc_info:
        call_gemini("Hi", "Be brief.")
    
    # Should have attempted 3 times
    assert len(client.calls) == 3, (
        f"Expected 3 attempts when usage_metadata is missing, got {len(client.calls)}"
    )
    # Error message should mention the failure
    assert "3 attempts" in str(exc_info.value)


def test_error_message_is_short_and_has_no_key(fake_gemini_extra, monkeypatch):
    """The GeminiAPIError message should be short and must not contain the API key."""
    fake_key = "fake-AIzaTest123456789012345678901234"
    monkeypatch.setenv("GEMINI_API_KEY", fake_key)
    
    # Plan: fail 3 times
    fake_gemini_extra(
        RuntimeError("503 overload"),
        RuntimeError("503 overload"),
        RuntimeError("503 overload")
    )
    
    with pytest.raises(GeminiAPIError) as exc_info:
        call_gemini("Hi", "Be brief.")
    
    error_msg = str(exc_info.value)
    
    # Message should be short (< 100 chars)
    assert len(error_msg) < 100, (
        f"Error message should be short (< 100 chars), got {len(error_msg)}: {error_msg}"
    )
    
    # Message must not contain the API key
    assert fake_key not in error_msg, (
        "Error message must not contain the API key"
    )


def test_no_key_in_logs(fake_gemini_extra, monkeypatch, caplog):
    """The API key must never appear in log output."""
    fake_key = "fake-AIzaTest456789012345678901234567"
    monkeypatch.setenv("GEMINI_API_KEY", fake_key)
    
    # Set log level to capture INFO logs
    caplog.set_level(logging.INFO)
    
    # Plan: succeed immediately
    fake_gemini_extra("ok")
    
    result = call_gemini("What is FinnacleDesk?", "Be helpful.")
    
    # Verify the call succeeded
    assert result["reply"] == "Hello from Gemini."
    
    # Check that the fake key does not appear anywhere in the logs
    log_text = caplog.text
    assert fake_key not in log_text, (
        f"API key must not appear in logs. Found in: {log_text}"
    )
