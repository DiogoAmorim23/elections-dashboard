# Descarrega os resultados de 2025 por concelho do site do MAI
# (www.eleicoes.mai.gov.pt/legislativas2025), que guarda um ficheiro json por territorio.
# O codigo de cada concelho e o DICO do geojson, por exemplo 0101 -> LOCAL-010100.
#
# Uso: python descarregar_concelhos.py
# Resultado: originais/concelhos_mai.json

import json
import time
import urllib.request

# pasta do site onde estao os resultados de cada territorio
BASE = "https://www.eleicoes.mai.gov.pt/legislativas2025/assets/static/territory-results/"


def ler_json(url):
    # faz o pedido ao site e converte a resposta de json para dicionario
    with urllib.request.urlopen(url, timeout=30) as resposta:
        return json.loads(resposta.read().decode("utf-8"))


# os codigos dos concelhos vem do geojson (o ficheiro tem BOM, por isso utf-8-sig)
with open("originais/ContinenteConcelhos.geojson", encoding="utf-8-sig") as f:
    geo = json.load(f)

# lista ordenada com o codigo de cada concelho
codigos = sorted(f["properties"]["DICO"] for f in geo["features"])

concelhos = {}
for i, codigo in enumerate(codigos):
    # endereco do ficheiro deste concelho, por exemplo ...LOCAL-010100-AR.json
    url = BASE + "territory-results-LOCAL-" + codigo + "00-AR.json"
    dados = ler_json(url)
    concelhos[codigo] = dados
    # mostra o progresso
    print(i + 1, "/", len(codigos), codigo, dados["territoryName"])
    # pequena pausa para nao sobrecarregar o servidor
    time.sleep(0.1)

# guarda todos os concelhos num so ficheiro
with open("originais/concelhos_mai.json", "w", encoding="utf-8") as f:
    json.dump(concelhos, f, ensure_ascii=False)

print("concelhos descarregados:", len(concelhos))
