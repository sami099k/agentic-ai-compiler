from __future__ import annotations

from pathlib import Path
from typing import Any, Dict

from compiler_assistant.agent import GeminiCompilerAgent
from compiler_assistant.compiler import CompilerNotFoundError, compile_cpp
from compiler_assistant.conversation import ConversationManager


class AnalysisPipeline:
	"""Week 7 pipeline: compile -> analyze -> structured agent response."""

	def __init__(
		self,
		*,
		agent: GeminiCompilerAgent | None = None,
		conversation_manager: ConversationManager | None = None,
	) -> None:
		self.agent = agent or GeminiCompilerAgent()
		self.conversation_manager = conversation_manager or ConversationManager()

	def run_fix_cycle(
		self,
		*,
		source_path: str | Path,
		session_id: str,
		rag_context: str = "No context available.",
	) -> Dict[str, Any]:
		source_file = Path(source_path).resolve()
		if not source_file.exists():
			raise FileNotFoundError(f"Source file not found: {source_file}")

		self.conversation_manager.start_session(session_id)

		source_code = source_file.read_text(encoding="utf-8")

		try:
			result = compile_cpp(source_file)
		except CompilerNotFoundError as exc:
			return {
				"status": "failed",
				"reason": "compiler_not_found",
				"message": str(exc),
				"session_id": session_id,
			}

		if result.success:
			self.conversation_manager.add_user_message(
				session_id,
				"Compilation succeeded without errors.",
			)
			self.conversation_manager.add_agent_message(
				session_id,
				"No fix needed. Your code compiles successfully.",
			)
			return {
				"status": "success",
				"session_id": session_id,
				"compiled": True,
				"error_count": 0,
				"fix_needed": False,
				"fixed_code": source_code,
				"explanation": "No changes needed.",
			}

		error_lines = [msg.raw for msg in result.messages] or [result.stderr]
		error_log = "\n".join(line for line in error_lines if line)

		self.conversation_manager.add_user_message(
			session_id,
			f"Please fix this C++ code. Compiler output:\n{error_log}",
		)

		agent_response = self.agent.generate_fix(
			source_code=source_code,
			error_log=error_log,
			conversation_manager=self.conversation_manager,
			session_id=session_id,
			rag_context=rag_context,
		)

		self.conversation_manager.add_agent_message(
			session_id,
			f"Category: {agent_response.error_category}; Explanation: {agent_response.explanation}",
		)

		return {
			"status": "success",
			"session_id": session_id,
			"compiled": False,
			"error_count": len([m for m in result.messages if m.severity.value == "error"]),
			"fix_needed": True,
			"fallback_used": agent_response.fallback_used,
			"error_category": agent_response.error_category,
			"explanation": agent_response.explanation,
			"fixed_code": agent_response.fix_code,
			"thought_process": agent_response.thought_process,
			"raw_model_text": agent_response.raw_text,
		}
