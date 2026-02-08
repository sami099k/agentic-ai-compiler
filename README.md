## Setup (Windows PowerShell)

1. Create and activate a virtual environment

```
python -m venv .venv
Set-ExecutionPolicy -Scope Process -ExecutionPolicy Bypass
./.venv/Scripts/Activate.ps1
```

2. Install dependencies

```
pip install -U pip
pip install python-dotenv
```

Alternatively, since `pyproject.toml` lists dependencies, you can install with:

```
pip install -e .
```

3. Configure environment variables

Create a `.env` file in this folder with:

```
GEMINI_API_KEY=your_api_key_here
```

4. Run the script

```
python main.py
```

Notes

- In PowerShell, `source` is not a command. Use `./.venv/Scripts/Activate.ps1` to activate.
- For CMD, use `.\\.venv\\Scripts\\activate.bat`. For Git Bash/WSL, `source .venv/bin/activate`.
