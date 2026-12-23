# bibliotecas
from __future__ import annotations
from typing import TYPE_CHECKING

if TYPE_CHECKING:
    from yt_dlp.extractor.common import _InfoDict

from collections import deque
from typing import TypedDict
import shlex

from discord.ext import commands
import discord

from mongus import utils
from mongus import constants

# classes
class Playable(TypedDict):
    url : str
    headers : str

class Queue(deque[Playable]):
    pass

class Queues(dict[str, Queue]):
    def make_serializable(self):
        return {guild_id: list(queue) for guild_id, queue in self.items()}


# variáveis
data : Queues = Queues()


# funções
def get_queue(guild_id : int) -> Queue | None:
    return data.get(str(guild_id))

def set_queue(guild_id : int, queue : Queue):
    data[str(guild_id)] = queue

    utils.dump_json('queues', data.make_serializable())

async def append_queue(ctx : commands.Context, info : _InfoDict):
    if not ctx.guild:
        raise ValueError('No guild in this context!')

    title = info.get('title') or 'Untitled'
    headers = info.get('http_headers') or {}
    url = info.get('url') or ''

    await ctx.send('tocando: **' + title + '**\n[link](' + url + ')')

    queue = get_queue(ctx.guild.id) or Queue()
    queue.append(
        {
            'url' : url,
            'headers' : ''.join(str(k) + ': ' + str(v) + '\r\n' for k, v in headers.items())
        }
    )

    set_queue(ctx.guild.id, queue)

    utils.dump_json('queues', data.make_serializable())

async def start_playing(guild_id : int, voice_client : discord.VoiceClient):
    queue = get_queue(guild_id)

    ffmpeg_options = {
        'before_options': '-reconnect 1 -reconnect_streamed 1 -reconnect_delay_max 5 -headers ',
        'options': '-vn'
    }

    if queue:
        info = queue[0]
        
        ffmpeg_options = constants.ffmpeg_options
        ffmpeg_options['before_options'] += shlex.quote(info['headers'])

        def after_playing(error : Exception | None):
            if error:
                raise error

            print('finished')

        voice_client.play(
            discord.FFmpegPCMAudio(
                source = info['url'],
                before_options = ffmpeg_options['before_options'],
                options = ffmpeg_options['options'],
                executable = 'ffmpeg',
            ),

            after = after_playing
        )
    else:
        await voice_client.disconnect()
