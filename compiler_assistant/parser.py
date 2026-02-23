from __future__ import annotations

import re
from typing import Iterable, List

from .models import CompilerMessage, CompilerMessageSeverity, ErrorCategory


_ANSI_ESCAPE_RE = re.compile(r"\x1b\[[0-9;]*m")


# Typical g++/gcc error format:
# file.cpp:line:column: error: message
_ERROR_LINE_RE = re.compile(
    r"^(?P<file>[^:\n]+):(?P<line>\d+):(?P<column>\d+):\s+"
    r"(?P<severity>error|warning|note):\s+(?P<message>.+)$",
    re.IGNORECASE,
)


# Fallback pattern for more relaxed matching when the exact GCC format
# is not present (e.g. localized messages or slightly different layouts).
_FALLBACK_DIAG_RE = re.compile(
    r"(?P<severity>error|warning|note)\s*:\s*(?P<message>.+)$",
    re.IGNORECASE,
)


def _strip_ansi(text: str) -> str:
    return _ANSI_ESCAPE_RE.sub("", text)


def _categorize_message(message: str, severity: CompilerMessageSeverity) -> ErrorCategory:
    lower = message.lower()

    if "undefined reference" in lower or "ld returned" in lower:
        return ErrorCategory.LINKER

    if any(kw in lower for kw in [
        "expected",
        "before",
        "invalid preprocessing directive",
        "unterminated",
        "stray '\'' in program",
    ]):
        return ErrorCategory.SYNTAX

    if any(kw in lower for kw in [
        "was not declared in this scope",
        "no matching function for call",
        "cannot convert",
        "invalid conversion",
        "does not name a type",
        "incomplete type",
        "cannot bind non-const lvalue reference",
    ]):
        return ErrorCategory.TYPE

    # Warnings are often about style or potential runtime issues
    if severity is CompilerMessageSeverity.WARNING and any(kw in lower for kw in [
        "may be used uninitialized",
        "signed and unsigned",
        "overflow",
        "unused variable",
    ]):
        return ErrorCategory.RUNTIME

    return ErrorCategory.OTHER


def parse_gcc_output(stderr: str, stdout: str = "") -> List[CompilerMessage]:
    """Parse raw g++/gcc output into structured CompilerMessage objects.

    Parameters
    ----------
    stderr:
        Standard error output from the compiler (where diagnostics are printed).
    stdout:
        Standard output from the compiler (rarely contains diagnostics, but
        included for completeness in case some environments send warnings there).
    """

    messages: List[CompilerMessage] = []

    def _iter_lines(streams: Iterable[str]):
        for text in streams:
            cleaned = _strip_ansi(text or "")
            for line in cleaned.splitlines():
                yield line.rstrip("\n")

    for line in _iter_lines((stderr, stdout)):
        match = _ERROR_LINE_RE.match(line)
        if match:
            groups = match.groupdict()
            severity_raw = groups["severity"].lower()
            file_name = groups["file"]
            line_text = groups["line"]
            column_text = groups["column"]
            message_text = groups["message"].strip()
        else:
            # Try a relaxed fallback that only requires severity and message.
            fb = _FALLBACK_DIAG_RE.search(line)
            if not fb:
                continue

            groups = fb.groupdict()
            severity_raw = groups["severity"].lower()
            file_name = ""
            line_text = None
            column_text = None
            message_text = groups["message"].strip()

        if severity_raw == "error":
            severity = CompilerMessageSeverity.ERROR
        elif severity_raw == "warning":
            severity = CompilerMessageSeverity.WARNING
        else:
            severity = CompilerMessageSeverity.NOTE

        try:
            line_no = int(line_text) if line_text is not None else None
        except ValueError:
            line_no = None

        try:
            column = int(column_text) if column_text is not None else None
        except ValueError:
            column = None
        category = _categorize_message(message_text, severity)

        messages.append(
            CompilerMessage(
                file=file_name,
                line=line_no,
                column=column,
                severity=severity,
                category=category,
                message=message_text,
                raw=line,
            )
        )

    return messages
