#!/usr/bin/env bash

uv sync

read -p "Insert token here: " TOKEN
echo "TOKEN=\"$TOKEN\"" > .env