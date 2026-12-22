# Installation

## Requirements
- Python 3.12 (tested on Windows 11)
- Free Groq API key from https://console.groq.com
- Port 8501 must be free
- Optional: Docker

## Windows
1. Extract the ZIP and open a terminal in the folder.
2. Run `setup.bat`
3. Open `.env` and set GROQ_API_KEY, ADMIN_PASSWORD and ANALYST_PASSWORD.
4. Run `run.bat` and open http://localhost:8501

## macOS / Linux
1. `chmod +x setup.sh run.sh`
2. `./setup.sh`
3. Edit `.env` as above.
4. `./run.sh`

## Docker
1. Copy `.env.example` to `.env` and fill in the values.
2. `docker compose up --build`
3. Open http://localhost:8501

## Verification
| Command | Expected result |
|---|---|
| `python -m src.pipeline` | prints metrics matching the report |
| `python -m pytest tests -q` | 6 passed |
| `streamlit run app/main.py` | login page at http://localhost:8501 |

## Troubleshooting
| Problem | Fix |
|---|---|
| GROQ_API_KEY is missing | Add the key to `.env` and save |
| ModuleNotFoundError: src | Run commands from the project root with `python -m` |
| Port 8501 in use | Run `streamlit run app/main.py --server.port 8502` |
| Python version error | Install Python 3.12 |
| Activate script blocked on Windows | Use Command Prompt, not PowerShell |
| Compliance not approved | Run the campaign again or lower the number of customers |