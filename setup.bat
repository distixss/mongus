python -m venv .venv
call .venv/Scripts/activate.bat
pip install -r config/requirements.txt
copy "config\.env.example" ".env"