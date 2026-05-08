 ## Thrive Control Center (Backend)
 
 ### Requirements
 - Python 3.11+
 
 ### Setup
 
 ```bash
 cd backend
 cp .env.example .env
 cp clients.example.yaml clients.yaml
 python3 -m venv .venv
 source .venv/bin/activate
 pip install -U pip
 pip install -e .
 ```
 
 ### Run
 
 ```bash
 cd backend
 source .venv/bin/activate
 uvicorn app.main:app --host 0.0.0.0 --port 8000 --reload
 ```
 
 Backend will be at `http://localhost:8000` and API docs at `http://localhost:8000/docs`.
