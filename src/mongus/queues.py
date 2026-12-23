# bibliotecas
if 1 == 2:
    from yt_dlp.extractor.common import _InfoDict
    
from collections import deque
from typing import TypedDict

from discord.ext import commands

from mongus import utils

# classes
class Playable(TypedDict):
    url : str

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
    url = info.get('url') or ''

    await ctx.send('tocando: **' + title + '**\n[link](' + url + ')')

    queue = get_queue(ctx.guild.id) or Queue()
    queue.append(
        {
            'url' : url,
        }
    )

    set_queue(ctx.guild.id, queue)

    utils.dump_json('queues', data.make_serializable())