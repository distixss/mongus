uv venv
call .venv/Scripts/activate.bat
uv pip install -r config/requirements.txt
mkdir .temp

set /p TOKEN="Insert token here: "
> .env echo TOKEN="%TOKEN%"