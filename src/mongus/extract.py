# bibliotecas
from __future__ import annotations

from typing import TYPE_CHECKING
import asyncio

from discord.ext import commands

import yt_dlp
from yt_dlp.utils import DownloadError

from mongus import constants

if TYPE_CHECKING:
    from yt_dlp.extractor.common import _InfoDict
    from yt_dlp import _Params

# variáveis
downloading = False


# função pra extrair info
def _extract(url : str, options : _Params):
    with yt_dlp.YoutubeDL(options) as ydl:
        return ydl.extract_info(url, download=False)


# função pra baixar video
def _download(url : str, options : _Params):
    with yt_dlp.YoutubeDL(options) as ydl:
        ydl.download(url)

# função pra parar um download
def stop_downloads():
    downloading = False


def is_downloading() -> bool:
    global downloading
    return downloading


# função pra tentar extrair um video por link
async def try_url(url : str, options : _Params, ctx : commands.Context, tries : int = 0) -> _InfoDict | None:
    global downloading

    if tries >= 5:
        return

    loop = asyncio.get_running_loop()

    try:
        # tenta extrair um video com o link 'url'
        info = await loop.run_in_executor(None, lambda: _extract(url, constants.extract_ydl_url))

        # se nas opções estiver abilitado pra baixar o video, verifica se ele ja foi baixado antes 
        with yt_dlp.YoutubeDL(options) as ydl:
            if ydl.in_download_archive(info) or info.get('entries'):
                # caso ja tenha sido baixado so retorna as informações
                return info
            elif not options.get('skip_download'):
                # mandar mensagem pra avisar que está baixando
                title = info.get('title') or 'Untitled'
                await ctx.send('baixando: **' + title + '**')

                # função pra o progresso de um download
                def progress_hook(d):
                    if not downloading:
                        raise Exception('STOPPED DOWNLOAD')

                options['progress_hooks'] = [progress_hook]

                # caso não tenha sido baixado, baixa o video
                try:
                    downloading = True
                    await loop.run_in_executor(None, lambda: _download(url, options))
                except Exception:
                    print('DOWNLOAD STOPPED')

                downloading = False

        # testa se o video extraido é valido
        if info.get('id') and (info.get('url') or info.get('entries')):
            from mongus import utils

            utils.dump_json('info', info)
            return info
        
    except DownloadError as message:
        # caso tenha dado erro transforma a mensagem de erro numa string
        message = str(message)
        
        # testa se o erro é por causa dos cookies ou youtube negando
        if '--cookies-from-browser' in message or 'Error 403' in message:
            # tenta extrair o mesmo video denovo
            return await try_url(url, options, ctx, tries + 1)


# função pra tentar extrair um video por pesquisa no youtube
async def try_query(query : str) -> _InfoDict:
    # procura por 10 videos no youtube usando a query e retorna o que achou
    return yt_dlp.YoutubeDL(constants.extract_ydl_query).extract_info('ytsearch10: ' + query)