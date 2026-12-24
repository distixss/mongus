# bibliotecas
from __future__ import annotations
from typing import TYPE_CHECKING

if TYPE_CHECKING:
    from yt_dlp import _Params

# opções padrões pra o yt_dlp quando for extrair um link
ydl_options_url : _Params = {
    'format': 'bestaudio[abr<=96]/bestaudio',
    'extract_flat' : 'in_playlist',
    #'no_warnings': True,
}

# opções padrões pra o yt_dlp quando for procurar no youtube
ydl_options_query : _Params = {
    'format': 'bestaudio[abr<=96]/bestaudio',
    'extract_flat' : True,
    #'no_warnings': True,
}

# opcões padrões pra o ffmpeg quando ele for tocar algo (com um espaço no final pra os headers)
ffmpeg_options = {
    'before_options': '-reconnect 1 -reconnect_streamed 1 -reconnect_delay_max 5 -loglevel debug -headers ',
    'options': '-vn'
}