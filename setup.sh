#!/bin/bash
python3.12 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
[ -f .env ] || cp .env.example .env
python -m src.pipeline
python -m src.make_sample
python -m src.db
echo "Setup finished. Put your Groq key in .env, then run ./run.sh"