# bibliotecas
from __future__ import annotations

from typing import TYPE_CHECKING
from typing import TypedDict

from collections import deque

from mongus import utils

if TYPE_CHECKING:
    from yt_dlp.extractor.common import _InfoDict

# classes
class Playable(TypedDict):
    headers : str
    title : str
    url : str

class Queue(deque[Playable]):
    pass

class Queues(dict[str, Queue]):
    def make_serializable(self):
        return {guild_id: list(queue) for guild_id, queue in self.items()}


# variáveis
data : Queues = Queues()


# funções
def get(guild_id : int) -> Queue | None:
    return data.get(str(guild_id))

def set(guild_id : int, queue : Queue = Queue()):
    data[str(guild_id)] = queue

    utils.dump_json('queues', data.make_serializable())

def popleft(guild_id : int) -> Queue:
    queue = get(guild_id)

    if queue == None:
        raise Exception('No queue to pop!')
    else:
        queue.popleft()

    set(guild_id, queue)
    utils.dump_json('queues', data.make_serializable())

    return queue

def append(guild_id : int, info : _InfoDict) -> Queue:
    headers = info.get('http_headers') or {}
    title = info.get('title') or 'Untitled'
    url = info.get('url') or ''

    queue = get(guild_id) or Queue()
    queue.append(
        {
            'url' : url,
            'title' : title,
            'headers' : ''.join(str(k) + ': ' + str(v) + '\r\n' for k, v in headers.items())
        }
    )

    set(guild_id, queue)
    utils.dump_json('queues', data.make_serializable())
    
    return queue