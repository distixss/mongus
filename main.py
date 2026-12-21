# Importing libraries and modules
import os
from dotenv import load_dotenv

import discord
from discord.ext import commands

import yt_dlp
import ffmpeg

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
@bot.command(name='help', aliases=['h', 'socorro', 'ajuda', 'comandos', 'c'] )
async def help(ctx):
    await ctx.send('comando de ajuda')

# Play Command
@bot.command(name='play', aliases=['p', 'tocar', 'escutar'])
async def play(ctx, *, query : str):

    ydl_opts = {
        'format': 'bestaudio [abr<=96] / bestaudio',
        'cookiefile': 'cookies.txt',
        'ignoreerrors': False,
    }

    info = yt_dlp.YoutubeDL(ydl_opts).extract_info(query, download=False)
    json.dump(info, open('data.json', 'w'), indent=1)

    await ctx.send('está tocando: ' + info.get('title') + ' ' + ' de: ' + info.get('channel'))

# Run the bot
bot.run(TOKEN)