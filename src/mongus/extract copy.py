# bibliotecas

import requests

a = requests.get(
    url = 'https://www.youtube.com/watch?v=Lfl_qSBZrM0&t=13s',
    timeout = 1
    )

print(a.status_code)