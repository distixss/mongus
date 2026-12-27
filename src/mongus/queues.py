# bibliotecas
from __future__ import annotations

from typing import TypedDict, Literal, TYPE_CHECKING
from collections import deque

if TYPE_CHECKING:
    from yt_dlp.extractor.common import _InfoDict

from mongus import utils

# classes
class Playable(TypedDict):
    type : Literal['local', 'stream']
    headers : str | None
    title : str
    path : str

class Queue(deque[Playable]):
    pass

class Queues(dict[str, Queue]):
    def make_serializable(self):
        return {guild_id: list(queue) for guild_id, queue in self.items()}


# variáveis
data : Queues = Queues()


# funções
def get(guild_id : int) -> Queue | None:
    global data

    return data.get(str(guild_id))

def set(guild_id : int, queue : Queue = Queue()):
    global data

    data[str(guild_id)] = queue

    utils.dump_json('queues', data.make_serializable())

def rotate(guild_id : int, offset : int) -> Queue:
    queue = get(guild_id)

    if queue == None:
        raise Exception('No queue to pop!')
    else:
        queue.rotate(offset)

    set(guild_id, queue)

    return queue

def popleft(guild_id : int) -> Queue:
    queue = get(guild_id)

    if queue == None:
        raise Exception('No queue to pop!')
    else:
        queue.popleft()

    set(guild_id, queue)

    return queue

def append(guild_id : int, info : Playable) -> Queue:
    global data

    queue = get(guild_id) or Queue()
    queue.append(
        {
            'path' : info['path'],
            'type' : info['type'],
            'title' : info['title'],
            'headers' : info['headers']
        }
    )

    set(guild_id, queue)
    utils.dump_json('queues', data.make_serializable())
    
    return queue


# transforma info extraida em um Playable pra adicionar numa lista 
def to_playable(type : Literal['local', 'stream'], info : _InfoDict) -> Playable:
    if type == 'local':
        path = '.downloads/' + info['id']
        headers = None
    elif type == 'stream':
        headers = utils.serialize_dict(info.get('http_headers') or {})
        path = info.get('url') or ''

    title = info.get('title') or 'Untitled'
    
    return {
        'path' : path,
        'type' : type,

        'headers' : headers,
        'title' : title,
    }