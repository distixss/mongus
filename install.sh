uv venv
source .venv/bin/activate
uv pip install -r config/requirements.txt
mkdir .temp

read -p "Insert token here: " TOKEN
echo "TOKEN=\"$TOKEN\"" > .env