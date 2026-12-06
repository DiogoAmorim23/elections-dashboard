Elections Dashboard - Legislativas 2025
Trabalho Prático 4 de PCM - ISEL


Autores

André Loreti Nº53903
Diogo Amorim Nº53563


Ficheiros

dashboard.qmd - dashboard Quarto com o código Observable JS
estilos.css - estilos do dashboard
preparar_dados.py - gera os ficheiros de dados a partir dos originais
descarregar_concelhos.py - descarrega os resultados por concelho do site do MAI
resultados.json - resultados de 2025 por círculo eleitoral
distritos.geojson - limites dos distritos
concelhos.json - resultados de 2025 por concelho
concelhos.geojson - limites dos concelhos
historico.json - resultados de 2022, 2024 e 2025 por círculo
2025_ar_mapa_resultados.xlsx - folha de cálculo original da CNE
ContinenteDistritos_geo.geojson - geojson original dos distritos
originais - dados originais usados nos extras


Execução

1. Instalar o Quarto (https://quarto.org/docs/get-started/).
2. Opcional, gerar de novo os dados. É preciso Python com a biblioteca openpyxl:
   pip install openpyxl
   python descarregar_concelhos.py
   python preparar_dados.py
3. Abrir o dashboard:
   quarto preview dashboard.qmd

O quarto preview abre um servidor local. Abrir o dashboard.html diretamente no browser não funciona porque os ficheiros json são carregados com fetch. É preciso ligação à internet para carregar o Leaflet e o fundo dos mapas.

Se o caminho de instalação do Quarto tiver acentos (por exemplo C:\Users\André), o render dá o erro "module 'modules/astshortcode' not found". Nesse caso, antes de correr o Quarto, no PowerShell:
   $env:QUARTO_SHARE_PATH = "C:\Users\ANDR~1\AppData\Local\Programs\Quarto\share"


Tratamento dos dados

Em vez de usar uma ferramenta online para converter a folha de cálculo, o preparar_dados.py lê o xlsx diretamente:
- guarda apenas as linhas com número de votos (ignora percentagens e mandatos)
- remove os valores "-" (partido não concorreu) e "c.r." (candidatura rejeitada)
- muda o nome da linha "Votos Val. Exp. (VVE)" para Validos
- inclui o total nacional com a chave Total

O resultados.json fica com o formato pedido no enunciado, por exemplo:
   "Inscritos": { "Aveiro": 642045, ..., "Total": 10848816 }
   "PS": { "Aveiro": 90030, ... }

O geojson dos distritos tem 17 MB. As coordenadas são arredondadas a 3 casas decimais e os pontos repetidos são removidos, ficando com 1.4 MB. Os nomes dos distritos passam de maiúsculas para o mesmo formato do json (SETÚBAL passa a Setúbal).

Concelhos: os resultados de 2025 por concelho vêm do site do MAI (eleicoes.mai.gov.pt/legislativas2025). O concelhos.json tem o mesmo formato do resultados.json, mas a chave é o código do concelho (1106 é Lisboa) e tem mais duas entradas, Nome e Distrito. Os votos válidos são a soma dos votos nos partidos. São os resultados da noite eleitoral, por isso podem ser um pouco diferentes do mapa oficial da CNE.

Limites dos concelhos: ficheiro ContinenteConcelhos.geojson do repositório github.com/nmota/caop_GeoJSON. As coordenadas estão em metros (sistema PT-TM06), por isso o script converte-as para latitude e longitude. Depois é simplificado como o dos distritos.

Histórico: folhas de cálculo oficiais da CNE de 2022 e 2024. Para comparar os anos, o PSD, o CDS e as suas coligações foram juntos num só partido, com o nome usado em 2025 (PPD/PSD.CDS-PP).


Funcionalidades

Página Mapas
- Indicadores: abstenção nacional, inscritos, votantes, distrito com menor e maior abstenção e partido mais votado.
- Mapa do partido mais votado em cada distrito, com legenda e tooltip. Ao clicar num distrito a tabela ao lado mostra os votos de todos os partidos nesse distrito. Ao clicar fora volta ao total nacional.
- Mapa de intensidade: escolhe-se um partido numa lista e a opacidade de cada distrito é votos do partido / votos válidos do distrito, comparado com o distrito onde o partido teve mais força. A tabela ao lado mostra os votos do partido em cada círculo.
- Em todos os mapas a região fica realçada ao passar o rato.

Página Concelhos (extra)
- Indicadores: número de concelhos, concelho com menor e maior abstenção e partido que ganhou mais concelhos.
- Mapa do partido mais votado em cada concelho. Ao clicar num concelho a tabela mostra os seus resultados. Sem concelho escolhido a tabela mostra quantos concelhos ganhou cada partido.
- Mapa de intensidade por partido nos concelhos, com a lista dos concelhos onde o partido teve maior percentagem.

Página Histórico (extra)
- Gráfico de linhas com a evolução dos 8 partidos mais votados em 2022, 2024 e 2025.
- Gráfico de barras com a abstenção nacional em cada ano.
- Mapa do partido mais votado por distrito em cada ano, com um botão Animar que mostra os anos em sequência.
- Mapa da variação de um partido entre 2022 ou 2024 e 2025, em pontos percentuais (azul subiu, vermelho desceu).
- Tabela com a percentagem do partido em cada círculo e ano.

Página Estatísticas (extra)
- Gráfico de barras da abstenção por círculo, com a linha da abstenção nacional.
- Gráfico de barras dos votos de cada partido a nível nacional.
- Mapa de calor com a percentagem dos 8 partidos mais votados em cada círculo.

Página Sunburst
- Gráfico circular com Portugal, partidos e distritos.
- Clicar num partido faz zoom, clicar no centro volta atrás.
- Tooltip com os votos e a percentagem.
- Código adaptado do exemplo observablehq.com/@d3/zoomable-sunburst.

Funções principais
- getPartyColors() - cores dos partidos
- votosPorDistrito(distrito) - votos de todos os partidos num distrito
- partyVotesByDistrict(partido) - votos de um partido em cada distrito
- votosEm(fonte, local) - o mesmo que votosPorDistrito, para os concelhos ou um ano do histórico
- criarMapa(geo, chave, estilo, tooltip, aoClicar) - cria um mapa Leaflet com distritos ou concelhos


Cores

Cada partido tem a cor que costuma usar (laranja para a AD, rosa para o PS, azul escuro para o CH, etc.), e as cores são as mesmas em todos os mapas, tabelas e gráficos. No mapa de variação usa-se azul e vermelho porque aí interessa ver se o partido subiu ou desceu.


Limitações

Os geojson só têm o continente, por isso os Açores, a Madeira e os círculos da emigração aparecem nas tabelas e gráficos mas não nos mapas.
O histórico é por distrito, porque a CNE só publica os resultados oficiais por círculo.
