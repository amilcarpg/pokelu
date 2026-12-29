"""Launch the local API with ignored .env credentials; never print their values."""
import os
from pathlib import Path
import subprocess
from dotenv import dotenv_values

root = Path(__file__).resolve().parent.parent
values = dotenv_values(root / ".env", encoding="utf-8-sig", interpolate=False)
environment = os.environ.copy()
environment["MISTRAL_API_KEY"] = environment.get("MISTRAL_API_KEY") or values.get("MISTRAL_API_KEY") or values.get("mistral") or ""
python = root / "backend/.venv/Scripts/python.exe"
raise SystemExit(subprocess.call([str(python), "-m", "uvicorn", "app.main:app", "--host", "127.0.0.1",
    "--port", "8001", "--no-access-log"], cwd=root / "backend", env=environment))
