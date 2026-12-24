# bibliotecas
from __future__ import annotations

from typing import TYPE_CHECKING

import yt_dlp
from yt_dlp.utils import DownloadError

from mongus import constants
from mongus import utils

if TYPE_CHECKING:
    from yt_dlp.extractor.common import _InfoDict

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
    # procura por 10 videos no youtube usando a query e retorna o que achou
    return yt_dlp.YoutubeDL(constants.ydl_options_query).extract_info('ytsearch10: ' + query, download=False)