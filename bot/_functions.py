# bibliotecas
if 1 == 2:
    from yt_dlp.extractor.common import _InfoDict

import yt_dlp
from yt_dlp.utils import DownloadError

from collections.abc import Iterable

from discord.ext import commands

import _constants as constants
import _queues as queues
import _utils as utils


# função pra tentar extrair um video por link
def try_url(url : str) -> _InfoDict | None:
    try: 
        # tenta extrair um video com o link "url"
        info = yt_dlp.YoutubeDL(constants.ydl_options_url).extract_info(url, download=False)
        
        # testa se o video extraido é valido
        if info.get('url') or info.get('entries'):
            return info
        
    except DownloadError as message:
        # caso tenha dado erro transforma a mensagem de erro numa string
        message = str(message)
        
        # testa se o erro é por causa dos cookies
        if '--cookies-from-browser' in message:
            # tenta extrair o mesmo video denovo
            return try_url(url)

    # se não conseguir extrair não retorna nada
    return


# função pra tentar extrair um video por pesquisa no youtube
def try_query(query : str) -> _InfoDict:
    # procura por 10 videos no youtube usando a query
    info = yt_dlp.YoutubeDL(constants.ydl_options_query).extract_info('ytsearch10: ' + query, download=False)

    # retorna o que achou
    return info


# função pra loopar por todos os videos numa lista e retorna quais são validos
async def extract_entries(ctx : commands.Context, entries : Iterable[_InfoDict], amount : int | None = None):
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
            await add_queue(ctx, info)
            extracted += 1
            
            if extracted == amount:
                break
        else:
            await ctx.send('falha ao tocar: **' + (entry.get('title') or 'Unnamed') + '**')
    

# função pra adicionar uma musica na fila
async def add_queue(ctx : commands.Context, info : _InfoDict):
    if not ctx.guild:
        return

    title = info.get('title') or ''
    url = info.get('url') or ''

    await ctx.send('tocando: **' + title + '**\n[link](' + url + ')')

    queues.append_queue(
        ctx.guild.id,
        {
            'url' : url,
        }
    )