# bibliotecas
import yt_dlp

import json
import os

# opções padrões pra o yt_dlp
ydl_options_url = {
    'format': 'bestaudio[abr<=96]/bestaudio',
    'extract_flat' : 'in_playlist',
    'skip_download' : True,
    'no_warnings': True,
}

ydl_options_query = {
    'format': 'bestaudio[abr<=96]/bestaudio',
    'extract_flat' : True,
    'skip_download' : True,
    'no_warnings': True,
}

# função pra mandar dados pra um json temporario
def dump_json(filename : str, data):
    path = '.temp/' + filename + '.json'

    with open(path, 'w') as file:
        json.dump(data, file, indent=1)


# função pra ler um json temporario
def read_json(filename : str) -> list:
    path = '.temp/' + filename + '.json'
    
    # se o arquivo não existir ainda cria ele
    if not os.path.exists(path):
        dump_json(filename, [])
    
    with open(path, 'r') as file:
        return json.load(file)


# função pra tentar extrair um video por link
def try_url(url : str) -> dict | None:
    try: 
        # tenta extrair um video com o link "url"
        info = yt_dlp.YoutubeDL(ydl_options_url).extract_info(url)
        
        # testa se o video extraido é valido
        if info.get('url') or info.get('entries'):
            return info
        
    except yt_dlp.utils.DownloadError as message:
        # caso tenha dado erro transforma a mensagem de erro numa string
        message = str(message)
        
        # testa se o erro é por causa dos cookies
        if '--cookies-from-browser' in message:
            # tenta extrair o mesmo video denovo
            return try_url(url)

    # se não conseguir extrair não retorna nada
    return None

# função pra tentar extrair um video por pesquisa no youtube
def try_query(query : str) -> dict | None:
    # loopa por 10 videos encontrados usando essa pesquisa
    for entry in yt_dlp.YoutubeDL(ydl_options_query).extract_info('ytsearch10: ' + query).get('entries'):
        # tenta extrair esse video
        info = try_url(entry.get('url'))

        # retorna caso der certo
        if info:
            return info

     # se não conseguir extrair não retorna nada
    return None