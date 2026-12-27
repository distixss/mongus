# bibliotecas
from pathlib import Path
from typing import Any

import json
import math
import os

# função pra mandar dados pra um json temporario
def dump_json(filename : str, data : Any = {}):
    path = '.temp/' + filename + '.json'

    with open(path, 'w') as file:
        json.dump(data, file, indent=1)


# função pra ler um json temporario
def read_json(filename : str) -> Any:
    path = '.temp/' + filename + '.json'
    
    # se o arquivo não existir cria ele com dados vazios (um dict vazio)
    if not os.path.exists(path):
        dump_json(filename)
    
    with open(path, 'r') as file:
        return json.load(file)


# transforma uma dict[str, str] em uma str que pode ser usado num json
def serialize_dict(data : dict[str, str]) -> str | None:
    serialized_data = ''

    for k, v in (data).items():
        serialized_data += str(k) + ': ' + str(v) + '\r\n'

    if serialized_data:
        return serialized_data


# limpa os videos baixados
def clear_downloads():
    for item in Path('.downloads').iterdir():
        if item.name != '.gitkeep':
            item.unlink()


# verifica se um valor é um número
def is_float(query : Any) -> float | None:
    try:
        number = float(query)

        if not math.isinf(number) and not math.isnan(number):
            return number
    except:
        return None