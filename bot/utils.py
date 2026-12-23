# bibliotecas
from __future__ import annotations

from typing import Any
from typing import TYPE_CHECKING

if TYPE_CHECKING:
    from yt_dlp.extractor.common import _InfoDict

import yt_dlp
from yt_dlp.utils import DownloadError

from collections.abc import Iterable

from discord.ext import commands

import json
import os

# opções padrões pra o yt_dlp
ydl_options_url : yt_dlp._Params = {
    'format': 'bestaudio[abr<=96]/bestaudio',
    'extract_flat' : 'in_playlist',
    'no_warnings': True,
}

ydl_options_query : yt_dlp._Params = {
    'format': 'bestaudio[abr<=96]/bestaudio',
    'extract_flat' : True,
    'no_warnings': True,
}

# função pra mandar dados pra um json temporario
def dump_json(filename : str, data) -> None:
    path = '.temp/' + filename + '.json'

    with open(path, 'w') as file:
        json.dump(data, file, indent=1)


# função pra ler um json temporario
def read_json(filename : str, fallback : Any = None) -> Any:
    path = '.temp/' + filename + '.json'
    
    # se o arquivo não existir cria ele
    if not os.path.exists(path):
        dump_json(filename, fallback)
    
    with open(path, 'r') as file:
        return json.load(file)


# função pra tentar extrair um video por link
def try_url(url : str) -> _InfoDict | None:
    try: 
        # tenta extrair um video com o link "url"
        info = yt_dlp.YoutubeDL(ydl_options_url).extract_info(url, download=False)
        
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
    info = yt_dlp.YoutubeDL(ydl_options_query).extract_info('ytsearch10: ' + query, download=False)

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
    

# função quando uma musica / som é adicionado na lista
async def add_queue(ctx : commands.Context, info : _InfoDict):
    title = info.get('title') or ''
    url = info.get('url') or ''

    await ctx.send('tocando: **' + title + '**\n[link](' + url + ')')