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
TOKEN = os.getenv('TOKEN')

# Setup of intents. Intents are permissions the bot has on the server
intents = discord.Intents.default()
intents.message_content = True
intents.voice_states = True

# Bot setup
bot = commands.Bot(command_prefix='.', intents=intents, help_command=None, case_insensitive=True)

# Bot ready-up code
@bot.event
async def on_ready():
    print(str(bot.user) + ' is online!')

# Help Command
@bot.command(name='help')
async def help(ctx):
    await ctx.send('comando de ajuda')

# Play Command
@bot.command(name='play')
async def play(ctx, *, query : str):

    # ydl_opts = {
    #     "format": "bestaudio [abr<=96] / bestaudio",
    #     "youtube_include_dash_manifest": False,
    #     "youtube_include_hls_manifest": False,
    #     "ignoreerrors": False,
    #     "extract_flat": "in_playlist",
    #     "skip_download": True,
    #     "no_warnings": True,
    #     "noplaylist": False
    # }

    info = yt_dlp.YoutubeDL().extract_info(query, download=False)

    json.dump(info, open('data.json', 'w'), indent=1)
    

# Run the bot
bot.run(TOKEN)