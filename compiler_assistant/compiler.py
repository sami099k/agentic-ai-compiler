from __future__ import annotations

import os
import shutil
import subprocess
from pathlib import Path
from typing import Iterable, List, Optional, Sequence

from .models import CompilationResult
from .parser import parse_gcc_output


class CompilerNotFoundError(RuntimeError):
    """Raised when the configured C++ compiler executable cannot be found."""


def _ensure_list(flags: Optional[Iterable[str]]) -> List[str]:
    if not flags:
        return []
    return [str(f) for f in flags]


def compile_cpp(
    source_file: Path | str,
    *,
    output_binary: Path | str | None = None,
    compiler: str = "g++",
    extra_flags: Optional[Sequence[str]] = None,
    timeout: int = 30,
) -> CompilationResult:
    """Compile a single C++ source file using g++/gcc.

    Parameters
    ----------
    source_file:
        Path to the C++ source file to compile.
    output_binary:
        Optional output binary path. If omitted, a sibling executable name
        derived from the source file will be used.
    compiler:
        Compiler executable name or absolute path (default: "g++").
    extra_flags:
        Additional compiler flags (e.g. ["-std=c++17", "-Wall"]).
    timeout:
        Maximum time in seconds to wait for the compiler to finish.
    """

    src_path = Path(source_file).resolve()
    if not src_path.exists():
        raise FileNotFoundError(f"Source file not found: {src_path}")

    if shutil.which(compiler) is None:
        raise CompilerNotFoundError(
            f"C++ compiler '{compiler}' not found on PATH. "
            "Install g++/gcc or provide an explicit path."
        )

    if output_binary is None:
        # On Windows, default to .exe; otherwise, no extension
        default_name = src_path.with_suffix(".exe" if os.name == "nt" else "").name
        out_path = src_path.with_name(default_name)
    else:
        out_path = Path(output_binary).resolve()

    flags: List[str] = ["-std=c++17", "-Wall", "-Wextra"]
    flags.extend(_ensure_list(extra_flags))

    cmd: List[str] = [compiler, str(src_path), "-o", str(out_path), *flags]

    proc = subprocess.run(
        cmd,
        capture_output=True,
        text=True,
        timeout=timeout,
    )

    messages = parse_gcc_output(proc.stderr or "", proc.stdout or "")

    return CompilationResult(
        success=proc.returncode == 0,
        returncode=proc.returncode,
        source_file=src_path,
        output_binary=out_path if out_path.exists() else None,
        command=cmd,
        stdout=proc.stdout or "",
        stderr=proc.stderr or "",
        messages=messages,
    )
