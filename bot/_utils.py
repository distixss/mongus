# bibliotecas
from typing import Any

import json
import os


# função pra mandar dados pra um json temporario
def dump_json(filename : str, data : Any = dict):
    path = '.temp/' + filename + '.json'

    with open(path, 'w') as file:
        json.dump(data, file, indent=1)


# função pra ler um json temporario
def read_json(filename : str) -> Any:
    path = '.temp/' + filename + '.json'
    
    # se o arquivo não existir cria ele com dados vazios (um dict vazio)
    if not os.path.exists(path):
        dump_json(filename, {})
    
    with open(path, 'r') as file:
        return json.load(file)