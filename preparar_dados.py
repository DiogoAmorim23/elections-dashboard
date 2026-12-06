import json
import math
import openpyxl

# ficheiros de entrada
FICHEIRO_2025 = "data/2025_ar_mapa_resultados.xlsx"
FICHEIRO_2024 = "originais/2024_ar_quadro_resultados.xlsx"
FICHEIRO_2022 = "originais/2022ar_quadro_resultados.xlsx"
GEO_DISTRITOS = "data/ContinenteDistritos_geo.geojson"
GEO_CONCELHOS = "originais/ContinenteConcelhos.geojson"
CONCELHOS_MAI = "originais/concelhos_mai.json"

# linhas da folha de calculo que nao sao partidos
NAO_PARTIDOS = ["Inscritos", "Votantes", "Brancos", "Nulos", "Validos"]


def guardar(nome, dados, indent=None):
    # sem indentacao o ficheiro fica mais pequeno (usado nos geojson)
    separadores = (",", ":") if indent is None else None
    # escreve o ficheiro em utf-8 para manter os acentos
    with open(nome, "w", encoding="utf-8") as f:
        json.dump(dados, f, ensure_ascii=False, indent=indent, separators=separadores)


def para_numero(valor):
    # numeros ficam como inteiros
    if isinstance(valor, (int, float)):
        return int(valor)
    # algumas folhas tem os numeros guardados como texto
    if isinstance(valor, str) and valor.isdigit():
        return int(valor)
    # "-" (partido nao concorreu) ou "c.r." (candidatura rejeitada) ficam de fora
    return None


def ler_folha_cne(ficheiro):
    # abre a primeira folha do ficheiro, com os valores ja calculados
    folha = openpyxl.load_workbook(ficheiro, data_only=True).active
    # passa todas as linhas para uma lista
    linhas = list(folha.iter_rows(values_only=True))

    # procura a linha com os nomes dos circulos (a que comeca em "Aveiro")
    inicio = 0
    while linhas[inicio][2] != "Aveiro":
        inicio += 1
    # os circulos estao nas colunas 2 a 23, a coluna 24 e o total nacional
    nomes = list(linhas[inicio][2:24]) + ["Total"]

    resultados = {}
    # percorre as linhas que estao depois dos nomes dos circulos
    for linha in linhas[inicio + 1:]:
        nome = linha[0]
        tipo = linha[1]
        # linhas sem nome sao percentagens ou mandatos, nao interessam
        if nome is None:
            continue
        # so ficam as linhas com numero de votos (os inscritos nao tem tipo)
        if nome != "Inscritos" and tipo != "Número":
            continue

        # os nomes destas linhas mudam de ano para ano, ficam sempre iguais
        if nome.startswith("Votos Val"):
            nome = "Validos"
        if nome.startswith("Votantes"):
            nome = "Votantes"

        valores = {}
        # junta cada circulo com o seu valor
        for distrito, valor in zip(nomes, linha[2:25]):
            numero = para_numero(valor)
            # so guarda as celulas que tem numero
            if numero is not None:
                valores[distrito] = numero
        resultados[nome] = valores

    return resultados, nomes


def grupo_partido(partido):
    # o PSD, o CDS e as suas coligacoes (AD, Madeira Primeiro, ...) contam como um so partido
    # para se poderem comparar os anos, com o nome usado em 2025
    if "PPD/PSD" in partido or partido == "CDS-PP":
        return "PPD/PSD.CDS-PP"
    # os outros partidos ficam com o mesmo nome
    return partido


def agrupar(resultados):
    agrupado = {}
    for chave, valores in resultados.items():
        # so os partidos e que sao agrupados
        if chave not in NAO_PARTIDOS:
            chave = grupo_partido(chave)
        # cria a entrada do grupo se ainda nao existir
        destino = agrupado.setdefault(chave, {})
        # soma os votos de cada distrito ao grupo
        for distrito, votos in valores.items():
            destino[distrito] = destino.get(distrito, 0) + votos
    return agrupado


def simplificar_anel(anel, converter=None):
    novo = []
    for x, y in anel:
        # converte as coordenadas para longitude/latitude, se for preciso
        if converter:
            x, y = converter(x, y)
        # arredonda a 3 casas decimais (cerca de 100 metros)
        ponto = [round(x, 3), round(y, 3)]
        # so guarda o ponto se for diferente do anterior
        if not novo or novo[-1] != ponto:
            novo.append(ponto)
    # o anel tem de acabar no mesmo ponto onde comeca
    if novo[0] != novo[-1]:
        novo.append(novo[0])
    return novo


def simplificar_geometria(geometria, converter=None):
    # um Polygon passa a ser um MultiPolygon com um so poligono, assim o codigo e igual para os dois
    if geometria["type"] == "Polygon":
        poligonos = [geometria["coordinates"]]
    else:
        poligonos = geometria["coordinates"]

    novos = []
    for poligono in poligonos:
        # simplifica cada anel do poligono (o contorno e os buracos)
        aneis = [simplificar_anel(anel, converter) for anel in poligono]
        # um anel precisa de pelo menos 4 pontos, os mais pequenos sao removidos
        aneis = [a for a in aneis if len(a) >= 4]
        # so guarda o poligono se ainda tiver aneis
        if aneis:
            novos.append(aneis)
    return {"type": "MultiPolygon", "coordinates": novos}


def pttm06_para_latlon(x, y):
    # o geojson dos concelhos usa o sistema PT-TM06/ETRS89 (EPSG:3763), em metros.
    # O leaflet precisa de longitude/latitude, por isso e feita a projecao inversa
    # de Mercator transversa (formulas do livro "Map Projections" de J. Snyder).

    # raio do equador e achatamento do elipsoide GRS80
    a = 6378137.0
    f = 1 / 298.257222101
    # excentricidade ao quadrado
    e2 = 2 * f - f * f
    # ponto de origem do sistema PT-TM06
    lat0 = math.radians(39.66825833)
    lon0 = math.radians(-8.13310833)

    def arco_meridiano(lat):
        # distancia ao longo do meridiano desde o equador ate a latitude lat
        return a * ((1 - e2 / 4 - 3 * e2 ** 2 / 64 - 5 * e2 ** 3 / 256) * lat - (3 * e2 / 8 + 3 * e2 ** 2 / 32 + 45 * e2 ** 3 / 1024) * math.sin(2 * lat) + (15 * e2 ** 2 / 256 + 45 * e2 ** 3 / 1024) * math.sin(4 * lat) - (35 * e2 ** 3 / 3072) * math.sin(6 * lat))

    # distancia no meridiano do ponto (a origem mais o y)
    m = arco_meridiano(lat0) + y
    # latitude aproximada do ponto
    mu = m / (a * (1 - e2 / 4 - 3 * e2 ** 2 / 64 - 5 * e2 ** 3 / 256))
    e1 = (1 - math.sqrt(1 - e2)) / (1 + math.sqrt(1 - e2))
    # latitude corrigida (latitude do pe do ponto no meridiano central)
    lat1 = mu + (3 * e1 / 2 - 27 * e1 ** 3 / 32) * math.sin(2 * mu) + (21 * e1 ** 2 / 16 - 55 * e1 ** 4 / 32) * math.sin(4 * mu) + (151 * e1 ** 3 / 96) * math.sin(6 * mu) + (1097 * e1 ** 4 / 512) * math.sin(8 * mu)

    # valores auxiliares das formulas
    ep2 = e2 / (1 - e2)
    c1 = ep2 * math.cos(lat1) ** 2
    t1 = math.tan(lat1) ** 2
    # raios de curvatura na latitude lat1
    n1 = a / math.sqrt(1 - e2 * math.sin(lat1) ** 2)
    r1 = a * (1 - e2) / (1 - e2 * math.sin(lat1) ** 2) ** 1.5
    # distancia ao meridiano central, em relacao ao raio
    d = x / n1

    # latitude e longitude finais, em radianos
    lat = lat1 - (n1 * math.tan(lat1) / r1) * (d ** 2 / 2 - (5 + 3 * t1 + 10 * c1 - 4 * c1 ** 2 - 9 * ep2) * d ** 4 / 24 + (61 + 90 * t1 + 298 * c1 + 45 * t1 ** 2 - 252 * ep2 - 3 * c1 ** 2) * d ** 6 / 720)
    lon = lon0 + (d - (1 + 2 * t1 + c1) * d ** 3 / 6 + (5 - 2 * c1 + 28 * t1 - 3 * c1 ** 2 + 8 * ep2 + 24 * t1 ** 2) * d ** 5 / 120) / math.cos(lat1)

    # o geojson usa a ordem longitude, latitude e em graus
    return math.degrees(lon), math.degrees(lat)


def gerar_distritos(nomes):
    # le o geojson original dos distritos
    with open(GEO_DISTRITOS, encoding="utf-8") as f:
        geo = json.load(f)

    # no geojson os nomes estao em maiusculas, passam a ficar iguais aos do json
    por_maiusculas = {n.upper(): n for n in nomes}

    for feature in geo["features"]:
        prop = feature["properties"]
        # troca o nome em maiusculas pelo nome normal (ex: SETÚBAL -> Setúbal)
        prop["Distrito"] = por_maiusculas[prop["Distrito"]]
        # reduz o numero de pontos dos limites
        feature["geometry"] = simplificar_geometria(feature["geometry"])

    # a informacao do sistema de coordenadas deixa de ser precisa
    geo.pop("crs", None)
    guardar("distritos.geojson", geo)
    print("distritos.geojson:", len(geo["features"]), "distritos")


def gerar_concelhos(nomes):
    # resultados descarregados do MAI
    with open(CONCELHOS_MAI, encoding="utf-8") as f:
        mai = json.load(f)
    # limites dos concelhos (o ficheiro tem BOM, por isso utf-8-sig)
    with open(GEO_CONCELHOS, encoding="utf-8-sig") as f:
        geo = json.load(f)

    # nomes dos distritos em maiusculas -> nome normal
    por_maiusculas = {n.upper(): n for n in nomes}

    # mesmo formato do resultados.json, mas a chave e o codigo do concelho (DICO)
    concelhos = {"Nome": {}, "Distrito": {}}
    for chave in NAO_PARTIDOS:
        concelhos[chave] = {}

    for feature in geo["features"]:
        prop = feature["properties"]
        # codigo do concelho, por exemplo 1106 para Lisboa
        codigo = prop["DICO"]
        # resultados de 2025 deste concelho
        atual = mai[codigo]["currentResults"]

        concelhos["Nome"][codigo] = mai[codigo]["territoryName"]
        concelhos["Distrito"][codigo] = por_maiusculas[prop["Distrito"]]
        concelhos["Inscritos"][codigo] = atual["subscribedVoters"]
        concelhos["Votantes"][codigo] = atual["numberVoters"]
        concelhos["Brancos"][codigo] = atual["blankVotes"]
        concelhos["Nulos"][codigo] = atual["nullVotes"]
        # o MAI nao da os votos validos, sao a soma dos votos nos partidos
        concelhos["Validos"][codigo] = sum(p["votes"] for p in atual["resultsParty"])

        # votos de cada partido neste concelho
        for p in atual["resultsParty"]:
            concelhos.setdefault(p["acronym"], {})[codigo] = p["votes"]

        # o geojson fica so com o que o dashboard usa
        feature["properties"] = {"codigo": codigo, "Concelho": concelhos["Nome"][codigo], "Distrito": concelhos["Distrito"][codigo]}
        # converte as coordenadas de metros para graus e reduz o numero de pontos
        feature["geometry"] = simplificar_geometria(feature["geometry"], pttm06_para_latlon)

    geo.pop("crs", None)
    guardar("concelhos.json", concelhos, indent=1)
    guardar("concelhos.geojson", geo)
    print("concelhos.json e concelhos.geojson:", len(geo["features"]), "concelhos")


def gerar_historico(resultados_2025):
    # le os tres anos e junta o PSD, o CDS e as coligacoes em cada um
    historico = {"2022": agrupar(ler_folha_cne(FICHEIRO_2022)[0]), "2024": agrupar(ler_folha_cne(FICHEIRO_2024)[0]), "2025": agrupar(resultados_2025)}
    guardar("historico.json", historico, indent=1)
    print("historico.json:", ", ".join(historico))


# resultados de 2025, com o formato pedido no enunciado
resultados, nomes = ler_folha_cne(FICHEIRO_2025)
guardar("resultados.json", resultados, indent=2)
print("resultados.json:", len(resultados), "entradas")

# restantes ficheiros
gerar_distritos(nomes)
gerar_historico(resultados)
gerar_concelhos(nomes)
