from pathlib import Path
import pandas as pd

# Default Excel location inside the ai-agent folder, per provided path.
AI_AGENT_ROOT = Path(__file__).resolve().parents[1]
DEFAULT_EXCEL_PATH = AI_AGENT_ROOT / "cd_error_catalog.xlsx"

def load_error_catalog(excel_path: str | Path = DEFAULT_EXCEL_PATH) -> pd.DataFrame:
    """Load the error catalog spreadsheet into a pandas DataFrame."""
    path = Path(excel_path)
    if not path.is_absolute():
        path = (Path(__file__).resolve().parent / path).resolve()

    if not path.exists():
        raise FileNotFoundError(f"Excel file not found at {path}")

    return pd.read_excel(path)


if __name__ == "__main__":
    df = load_error_catalog()
    print(df.head())
