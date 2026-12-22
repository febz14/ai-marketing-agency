@echo off
py -3.12 -m venv .venv
call .venv\Scripts\activate
pip install -r requirements.txt
if not exist .env copy .env.example .env
python -m src.pipeline
python -m src.make_sample
python -m src.db
echo Setup finished. Put your Groq key in .env, then run run.bat