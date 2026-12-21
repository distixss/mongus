#!/bin/bash

python3.15 -m venv .venv
source .venv/bin/activate
pip install -r config/requirements.txt
cp config/.env.example .env 