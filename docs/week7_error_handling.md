# Week 7 – Error Handling Documentation

This document lists failure scenarios handled in the Week 7 implementation and
how the system responds safely.

## 1) Missing Gemini API Key

**Trigger:** `GEMINI_API_KEY` is not set and no injected client is provided.

**Handling:** `GeminiCompilerAgent._build_client()` raises a controlled runtime
error; `generate_fix()` catches the failure path and returns a fallback response.

**System behavior:**

- No crash in conversation loop.
- Original source code is preserved.
- Response includes `error_category = "API Failure"` and a clear explanation.

## 2) `google-genai` Package Not Installed

**Trigger:** Import error while building Gemini client.

**Handling:** Import is wrapped and converted into a clear runtime error.

**System behavior:**

- Agent returns fallback response from `generate_fix()`.
- The pipeline continues and reports fallback usage.

## 3) Gemini API Runtime Failure (timeout/network/429/5xx)

**Trigger:** Exception raised during `client.models.generate_content(...)`.

**Handling:** `generate_fix()` catches all runtime exceptions and returns a
safe fallback payload.

**System behavior:**

- No unhandled exception escapes to caller.
- `fallback_used = true` indicates degraded mode.
- Conversation history remains intact for retry.

## 4) Invalid or Non-JSON Model Output

**Trigger:** Model returns plain text, malformed JSON, or markdown-wrapped JSON.

**Handling:** `_extract_json()` attempts strict JSON parse, then code-block
JSON extraction, then outer-brace extraction. If all fail, fallback is returned.

**System behavior:**

- Prevents parsing crashes.
- Preserves raw model text for debugging.
- Returns deterministic fallback structure.

## 5) Compiler Not Found in Pipeline

**Trigger:** `g++` is not installed or not on PATH.

**Handling:** `compile_cpp()` raises `CompilerNotFoundError`; pipeline catches it
and returns a structured failed status object.

**System behavior:**

- No hard crash.
- Caller receives `status = "failed"` with `reason = "compiler_not_found"`.

## 6) Missing Source File

**Trigger:** Pipeline receives a non-existent source path.

**Handling:** `run_fix_cycle()` raises `FileNotFoundError` early.

**System behavior:**

- Fails fast and explicitly.
- Avoids hidden downstream errors.

## 7) Conversation State Integrity

**Trigger:** Unknown or new session ID passed into manager.

**Handling:** Session is created automatically on first message.

**System behavior:**

- Supports multi-turn, multi-session usage.
- Prevents key errors and state corruption.
