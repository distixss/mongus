uv venv
call .venv/Scripts/activate.bat
uv pip install -r config/requirements.txt
copy "config\.env.example" ".env"
mkdir .temp