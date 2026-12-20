# Importing libraries and modules
import os
from dotenv import load_dotenv

import discord
from discord.ext import commands

import yt_dlp

from collections import deque
import asyncio

import math
import json
import random

# Environment variables for tokens and other sensitive data
load_dotenv(override=True)
TOKEN = os.getenv("TOKEN")