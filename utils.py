# Importing libraries and modules
import os
from dotenv import load_dotenv

import discord
from discord.ext import commands

import yt_dlp
from yt_dlp.utils import DownloadError, UnsupportedError

from collections import deque
import asyncio

import math
import json
import random

def try_url(query : str) -> dict | None:
    ydl_opts = {
        'format': 'bestaudio[abr<=96]/bestaudio',
        'skip_download' : True,
        'no_warnings': True,
    }
        
    try: 
        return yt_dlp.YoutubeDL(ydl_opts).extract_info(query)
    
    except DownloadError as message:

        if '--cookies-from-browser' in message:
            try_url(query)
    
    return None