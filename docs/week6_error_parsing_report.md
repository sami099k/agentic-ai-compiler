# Week 6 – Compiler Interface & Output Parsing: Error Parsing Test Report

## Overview

This document summarizes the setup for testing the compiler interface and
error parsing logic for the _Conversation Agentic AI Compiler Assistant_.
The goal is to verify that:

- The `compiler_assistant.compiler.compile_cpp` function can invoke `g++` on
  sample C++ files.
- The `compiler_assistant.parser.parse_gcc_output` function correctly extracts
  file, line, column, severity, and message.
- The categorization logic in `compiler_assistant.models.ErrorCategory` assigns
  a reasonable error category (syntax, type, linker, runtime, other).

## Test Environment

- Compiler: `g++` (any reasonably recent GCC version)
- Operating System: Windows (WSL or MinGW) or Linux
- Command to run tests:

```bash
python -m compiler_assistant.run_error_tests
```

> Note: If `g++` is not on `PATH`, adjust the `compiler` argument in
> `compile_cpp` or install a C++ toolchain.

## Sample Faulty C++ Programs

The following 10 sample programs with intentional errors are located in
`compiler_assistant/samples`:

1. `01_missing_semicolon.cpp` – Missing semicolon at end of `std::cout` line.
2. `02_undeclared_variable.cpp` – Use of undeclared identifier `y`.
3. `03_type_mismatch.cpp` – Passing `double` values to a function expecting `int`.
4. `04_missing_return.cpp` – Missing `return` statement in a non-void function.
5. `05_missing_include.cpp` – Use of `std::string` without including `<string>`.
6. `06_wrong_namespace.cpp` – Using non-existent namespace `stdx`.
7. `07_unterminated_string.cpp` – Unterminated string literal.
8. `08_template_mismatch.cpp` – Pushing `const char*` into `std::vector<int>`.
9. `09_undefined_reference.cpp` – Undefined reference to function `foo()`.
10. `10_invalid_conversion.cpp` – Invalid `static_cast` between unrelated pointers.

Each of these files is expected to produce at least one compiler diagnostic
reported by `g++`.

## How to Run the Tests

1. Ensure you are in the project root directory (where `pyproject.toml` lives).
2. Run the test script:

```bash
python -m compiler_assistant.run_error_tests
```

3. The script will output a JSON array; each entry includes:

- `file` – The sample file name.
- `success` – Whether compilation succeeded (`false` is expected here).
- `returncode` – The compiler process return code.
- `error_count` – Number of parsed error diagnostics.
- `categories` – Set of inferred error categories.

## Interpreting Results

For a successful Week 6 implementation, you should observe that:

- All 10 programs fail to compile (`success` is `false`).
- At least one `error` message is parsed for each sample.
- Categories are sensible (e.g., missing semicolon → `syntax`,
  undefined reference → `linker`, undeclared variable → `type`).

You can extend this report with screenshots or copied JSON output from
actual runs to include in your lab submission.
