# bibliotecas
from __future__ import annotations
from typing import TYPE_CHECKING

if TYPE_CHECKING:
    from yt_dlp.extractor.common import _InfoDict

import yt_dlp
from yt_dlp.utils import DownloadError

from discord.ext import commands

from collections.abc import Iterable

from mongus import constants
from mongus import queues
from mongus import utils

# função pra tentar extrair um video por link
def try_url(url : str) -> _InfoDict | None:
    try: 
        # tenta extrair um video com o link 'url'
        info = yt_dlp.YoutubeDL(constants.ydl_options_url).extract_info(url, download=False)
        
        # testa se o video extraido é valido
        if info.get('url') or info.get('entries'):
            utils.dump_json('info', info)
            return info
        
    except DownloadError as message:
        # caso tenha dado erro transforma a mensagem de erro numa string
        message = str(message)
        
        # testa se o erro é por causa dos cookies
        if '--cookies-from-browser' in message:
            # tenta extrair o mesmo video denovo
            return try_url(url)


# função pra tentar extrair um video por pesquisa no youtube
def try_query(query : str) -> _InfoDict:
    # procura por 10 videos no youtube usando a query
    info = yt_dlp.YoutubeDL(constants.ydl_options_query).extract_info('ytsearch10: ' + query, download=False)

    # retorna o que achou
    return info


# função pra loopar por todos os videos numa lista e retorna quais são validos
async def extract_entries(ctx : commands.Context, entries : Iterable[_InfoDict], amount : int | None = None):
    if not ctx.guild:
        return
    
    extracted = 0
    
    # caso a quantidade de videos pra extrair não tenha sido especificado
    if not amount:
        amount = len(list(entries))
    
    # loopa por todos os videos
    for entry in entries:
        # tenta extrair as informações desse video
        info = try_url(entry.get('url') or '')

        # verifica se esse video é valido
        if info:
            await queues.append_queue(ctx, info)
            extracted += 1
            
            if extracted == amount:
                break
        else:
            await ctx.send('falha ao tocar: **' + (entry.get('title') or 'Unnamed') + '**')