# bibliotecas
from collections import deque
from typing import TypedDict

import _utils as utils


# classes
class Playable(TypedDict):
    url : str

class Queue(deque[Playable]):
    pass

class Queues(dict[str, Queue]):
    def make_serializable(self):
        return {guild_id: list(queue) for guild_id, queue in self.items()}


# variáveis
queues : Queues = Queues()


# funções
def get_queue(guild_id : int) -> Queue | None:
    return queues.get(str(guild_id))

def add_queue(guild_id : int):
    if get_queue(guild_id):
        raise IndexError('Queue already added!')
    else:
        queues[str(guild_id)] = Queue()

def append_queue(guild_id : int, to_append : Playable):
    queue = get_queue(guild_id)

    if queue == None:
        raise IndexError('No queue to append!')
    else:
        queue.append(to_append)

    utils.dump_json('queues', queues.make_serializable())