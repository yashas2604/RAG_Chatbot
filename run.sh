#!/bin/zsh
# activate venv
source backend/venv/bin/activate

# start backend in background
cd backend
uvicorn server:app --reload --port 8000 &
cd ..

# start frontend
streamlit run frontend.py