# bibliotecas
from __future__ import annotations

from typing import TYPE_CHECKING

if TYPE_CHECKING:
    from yt_dlp import _Params

# opções padrões pra o yt_dlp quando for extrair um link
extract_ydl_url : _Params = {
    'format': 'bestaudio[abr<=96]/bestaudio',
    'extract_flat' : 'in_playlist',
    'skip_download' : 'True',
    'no_warnings' : True,
    'js_runtimes' : {},
}

# opções padrões pra o yt_dlp quando for procurar no youtube
extract_ydl_query : _Params = {
    'format': 'bestaudio[abr<=96]/bestaudio',
    'skip_download' : 'True',
    'extract_flat' : True,
}

# opções padrões pra o yt_dlp quando for baixar um link
download_ydl : _Params = {
    'download_archive' : '.downloads/archive.txt',
    'format' : 'bestaudio[abr<=96]/bestaudio',
    'outtmpl' : '%(id)s',

    'paths' : {
        'home' : '.downloads',
    },
}

# opcões padrões pra o ffmpeg quando ele for tocar algo streamado
ffmpeg_stream_options = {
    'before_options': '-reconnect 1 -reconnect_streamed 1 -reconnect_delay_max 5 -loglevel debug -headers ',
    'options': '-vn'
}

# opcões padrões pra o ffmpeg quando ele for tocar algo local
ffmpeg_local_options = {
    'before_options': '-loglevel debug',
    'options': '-vn'
}

