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


# limita um numero entre dois numeros
def clamp(number : float | int, min : float | int, max : float | int) -> float | int:
    if number < min:
        return min
    elif number > max:
        return max
    else:
        return number


# limpa os videos baixados
def clear_downloads():
    for item in Path('.downloads').iterdir():
        if item.name != '.gitkeep':
            item.unlink()


# arruma um número pra não ter um .0 desnecessário no final (1.0 -> 1) quando transformado em texto
def to_text(number : float) -> str:
    if str(number) != str(int(number)) and number == int(number):
        return str(int(number))
    else:
        return str(number)


# verifica se um valor é um número
def is_float(query : Any) -> float | None:
    try:
        number = float(query)

        if not math.isinf(number) and not math.isnan(number):
            return number
    except:
        return None