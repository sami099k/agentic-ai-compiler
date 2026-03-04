from __future__ import annotations

from dataclasses import dataclass, field
from datetime import datetime, timezone
from typing import Dict, List, Optional
from uuid import uuid4


@dataclass
class ConversationMessage:
    role: str
    content: str      
    timestamp: str = field(
        default_factory=lambda: datetime.now(timezone.utc).isoformat(timespec="seconds")
    )


@dataclass
class ConversationSession:
    session_id: str
    messages: List[ConversationMessage] = field(default_factory=list)


class ConversationManager:
    """Manages multi-turn chat history across multiple sessions."""

    def __init__(self) -> None:
        self._sessions: Dict[str, ConversationSession] = {}

    def start_session(self, session_id: Optional[str] = None) -> str:
        sid = session_id or f"session-{uuid4().hex[:8]}"
        if sid not in self._sessions:
            self._sessions[sid] = ConversationSession(session_id=sid)
        return sid

    def add_message(self, session_id: str, role: str, content: str) -> None:
        if session_id not in self._sessions:
            self.start_session(session_id)

        self._sessions[session_id].messages.append(
            ConversationMessage(role=role.strip().lower(), content=content.strip())
        )

    def add_user_message(self, session_id: str, content: str) -> None:
        self.add_message(session_id=session_id, role="user", content=content)

    def add_agent_message(self, session_id: str, content: str) -> None:
        self.add_message(session_id=session_id, role="assistant", content=content)

    def get_messages(self, session_id: str, limit: Optional[int] = None) -> List[ConversationMessage]:
        session = self._sessions.get(session_id)
        if not session:
            return []
        if limit is None or limit >= len(session.messages):
            return list(session.messages)
        return session.messages[-limit:]

    def format_history(self, session_id: str, max_messages: int = 8) -> str:
        messages = self.get_messages(session_id=session_id, limit=max_messages)
        if not messages:
            return "No previous conversation history."

        lines = []
        for message in messages:
            role = "User" if message.role == "user" else "Assistant"
            lines.append(f"[{message.timestamp}] {role}: {message.content}")
        return "\n".join(lines)

    def clear_session(self, session_id: str) -> None:
        self._sessions.pop(session_id, None)
