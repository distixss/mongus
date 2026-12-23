#!/usr/bin/env bash

uv sync
mkdir .temp

read -p "Insert token here: " TOKEN
echo "TOKEN=\"$TOKEN\"" > .env