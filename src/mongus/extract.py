# bibliotecas
from __future__ import annotations

from typing import TYPE_CHECKING

import yt_dlp
from yt_dlp.utils import DownloadError

from mongus import constants

if TYPE_CHECKING:
    from yt_dlp.extractor.common import _InfoDict
    from yt_dlp import _Params

# função pra tentar extrair um video por link
def try_url(url : str, options : _Params, tries : int = 0) -> _InfoDict | None:
    if tries >= 5:
        return
        
    try: 
        # tenta extrair um video com o link 'url'
        with yt_dlp.YoutubeDL(constants.extract_ydl_url) as ydl:
            info = ydl.extract_info(url, download=False)

        # se nas opções estiver abilitado pra baixar o video, verifica se ele ja foi baixado antes 
        with yt_dlp.YoutubeDL(options) as ydl:
            if ydl.in_download_archive(info) or info.get('entries'):
                # caso ja tenha sido baixado so retorna as informações
                return info
            elif not options.get('skip_download'):
                # caso não tenha sido baixado, baixa o video
                ydl.download(url)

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
            return try_url(url, options, tries + 1)


# função pra tentar extrair um video por pesquisa no youtube
def try_query(query : str) -> _InfoDict:
    # procura por 10 videos no youtube usando a query e retorna o que achou
    return yt_dlp.YoutubeDL(constants.extract_ydl_query).extract_info('ytsearch10: ' + query)