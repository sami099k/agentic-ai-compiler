from __future__ import annotations

import json
from pathlib import Path

from compiler_assistant.agent import GeminiCompilerAgent
from compiler_assistant.conversation import ConversationManager
from pipelines.pipeline import AnalysisPipeline


class _FakeResponse:
    def __init__(self, text: str) -> None:
        self.text = text


class _FakeModels:
    def __init__(self, text: str = "", should_raise: bool = False) -> None:
        self._text = text
        self._should_raise = should_raise

    def generate_content(self, *, model: str, contents: str):
        if self._should_raise:
            raise RuntimeError("simulated api failure")
        return _FakeResponse(self._text)


class _FakeClient:
    def __init__(self, text: str = "", should_raise: bool = False) -> None:
        self.models = _FakeModels(text=text, should_raise=should_raise)


def test_conversation_manager_keeps_multi_turn_history() -> None:
    manager = ConversationManager()
    session_id = manager.start_session("test-session")

    manager.add_user_message(session_id, "first question")
    manager.add_agent_message(session_id, "first answer")
    manager.add_user_message(session_id, "second question")

    messages = manager.get_messages(session_id)
    assert len(messages) == 3
    assert messages[0].content == "first question"
    assert messages[1].content == "first answer"
    assert "second question" in manager.format_history(session_id)


def test_agent_extracts_structured_json_response() -> None:
    payload = {
        "thought_process": "Semicolon is missing.",
        "fix_code": "int main(){return 0;}",
        "explanation": "Added missing syntax.",
        "error_category": "Syntax Error",
    }
    fake_client = _FakeClient(text=json.dumps(payload))

    manager = ConversationManager()
    session_id = manager.start_session("s1")
    manager.add_user_message(session_id, "please fix")

    agent = GeminiCompilerAgent(client=fake_client)
    response = agent.generate_fix(
        source_code="int main(){return 0}",
        error_log="error: expected ';'",
        conversation_manager=manager,
        session_id=session_id,
    )

    assert response.fallback_used is False
    assert response.error_category == "Syntax Error"
    assert "return 0;" in response.fix_code


def test_agent_handles_api_failure_gracefully() -> None:
    fake_client = _FakeClient(should_raise=True)
    manager = ConversationManager()
    session_id = manager.start_session("s2")

    agent = GeminiCompilerAgent(client=fake_client)
    response = agent.generate_fix(
        source_code="int main(){return 0}",
        error_log="error: anything",
        conversation_manager=manager,
        session_id=session_id,
    )

    assert response.fallback_used is True
    assert response.error_category == "API Failure"
    assert response.fix_code == "int main(){return 0}"


def test_pipeline_returns_compiler_not_found_without_crashing(tmp_path: Path) -> None:
    source = tmp_path / "demo.cpp"
    source.write_text("int main(){return 0;}", encoding="utf-8")

    fake_client = _FakeClient(text="{}")
    pipeline = AnalysisPipeline(agent=GeminiCompilerAgent(client=fake_client))

    result = pipeline.run_fix_cycle(
        source_path=source,
        session_id="pipeline-session",
    )

    assert "status" in result
    assert result["status"] in {"success", "failed"}
