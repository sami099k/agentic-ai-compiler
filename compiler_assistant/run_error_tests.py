from __future__ import annotations

import json
from pathlib import Path

from .compiler import compile_cpp, CompilerNotFoundError
from .models import ErrorCategory, CompilerMessageSeverity


SAMPLES_DIR = Path(__file__).with_suffix("").parent / "samples"


def main() -> None:
    sample_files = sorted(SAMPLES_DIR.glob("*.cpp"))
    if not sample_files:
        print(f"No sample files found in {SAMPLES_DIR}")
        return

    try:
        results = [compile_cpp(path) for path in sample_files]
    except CompilerNotFoundError as exc:
        print(str(exc))
        return

    summary = []
    for result in results:
        errors = [m for m in result.messages if m.severity == CompilerMessageSeverity.ERROR]
        summary.append(
            {
                "file": str(result.source_file.name),
                "success": result.success,
                "returncode": result.returncode,
                "error_count": len(errors),
                "categories": sorted({m.category.value for m in errors}),
            }
        )

    print(json.dumps(summary, indent=2))


if __name__ == "__main__":  # pragma: no cover
    main()
