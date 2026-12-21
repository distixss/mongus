#!/bin/bash

uv venv
source .venv/bin/activate
uv pip install -r config/requirements.txt
cp config/.env.example .env 
mkdir temp