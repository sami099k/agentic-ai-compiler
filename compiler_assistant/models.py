from __future__ import annotations

from dataclasses import dataclass
from enum import Enum, auto
from pathlib import Path
from typing import List, Optional


class CompilerMessageSeverity(str, Enum):
    ERROR = "error"
    WARNING = "warning"
    NOTE = "note"


class ErrorCategory(str, Enum):
    SYNTAX = "syntax"
    TYPE = "type"
    LINKER = "linker"
    RUNTIME = "runtime"
    OTHER = "other"


@dataclass
class CompilerMessage:
    file: str
    line: Optional[int]
    column: Optional[int]
    severity: CompilerMessageSeverity
    category: ErrorCategory
    message: str
    raw: str


@dataclass
class CompilationResult:
    success: bool
    returncode: int
    source_file: Path
    output_binary: Optional[Path]
    command: List[str]
    stdout: str
    stderr: str
    messages: List[CompilerMessage]
