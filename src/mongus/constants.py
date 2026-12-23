# bibliotecas
import yt_dlp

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