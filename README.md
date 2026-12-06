Elections Dashboard - Legislativas 2025
Trabalho Prático 4 de PCM - ISEL


Autores

André Loreti, n.º 53903
Diogo Amorim, n.º 53563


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
data - ficheiros originais fornecidos pelo professor (folha de cálculo da CNE e o geojson original dos distritos)
originais - dados originais usados nos extras


Execução

1. Para usar o comando quarto preview, instalar o Quarto (https://quarto.org/docs/get-started/).
2. Opcional, gerar novamente os dados. Para isso, é necessário ter Python e instalar a biblioteca openpyxl:
   pip install openpyxl
   python descarregar_concelhos.py
   python preparar_dados.py
3. Para abrir o dashboard com o Quarto, executar o seguinte comando no terminal, a partir da pasta do projeto:
   quarto preview dashboard.qmd

O comando "quarto preview dashboard.qmd" inicia um servidor local e abre o dashboard no browser.
Também é possível usar a extensão Live Server no VS Code: no Explorer, clicar com o botão direito em dashboard.html e escolher "Open with Live Server". Abrir o ficheiro com duplo clique pode não funcionar, porque o browser pode bloquear o carregamento dos ficheiros JSON através de "fetch" quando a página é aberta com o endereço file://. É necessária ligação à internet para carregar o Leaflet e os mapas de fundo.

Tratamento dos dados

Em vez de usar uma ferramenta online para converter a folha de cálculo, o script preparar_dados.py lê diretamente o ficheiro XLSX:
- Guarda apenas as linhas com números de votos (ignora percentagens e mandatos).
- Remove os valores "-" (partido não concorreu) e "c.r." (candidatura rejeitada).
- Muda o nome da linha "Votos Val. Exp. (VVE)" para "Validos".
- Inclui o total nacional com a chave Total.

O ficheiro resultados.json segue o formato pedido no enunciado. Por exemplo:
  "Inscritos": { "Aveiro": 642045, ..., "Total": 10848816 },
  "PS": { "Aveiro": 90030, ... }

O ficheiro GeoJSON dos distritos tem 17 MB. As coordenadas são arredondadas a três casas decimais e os pontos repetidos são removidos, reduzindo o ficheiro para 1,4 MB. Os nomes dos distritos são uniformizados para corresponderem aos do ficheiro JSON (por exemplo, SETÚBAL passa a Setúbal).

Concelhos: os resultados de 2025 por concelho vêm do site do MAI (https://www.eleicoes.mai.gov.pt/legislativas2025). O ficheiro concelhos.json segue o mesmo formato de resultados.json, mas usa o código do concelho como chave (por exemplo, 1106 é Lisboa) e inclui também os campos Nome e Distrito. Os votos válidos correspondem à soma dos votos nos partidos. Como são os resultados da noite eleitoral, podem diferir ligeiramente dos valores do mapa oficial da CNE.

Limites dos concelhos: o ficheiro ContinenteConcelhos.geojson vem do repositório https://github.com/nmota/caop_GeoJSON. As coordenadas estão em metros (sistema PT-TM06), por isso o script converte-as para latitude e longitude e simplifica o ficheiro, tal como faz com o dos distritos.

Histórico: são usadas as folhas de cálculo oficiais da CNE de 2022 e 2024. Para comparar os anos, o PSD, o CDS e as respetivas coligações são agrupados sob o nome usado em 2025 (PPD/PSD.CDS-PP).


Funcionalidades

Página Mapas
- Indicadores: abstenção nacional, número de inscritos e votantes, distritos com menor e maior abstenção e partido mais votado.
- Mapa do partido mais votado em cada distrito, com legenda e tooltip. Ao clicar num distrito, a tabela ao lado mostra os votos de todos os partidos nesse distrito. Ao clicar fora de um distrito, a tabela volta a mostrar o total nacional.
- Mapa de intensidade: permite escolher um partido numa lista. A opacidade de cada distrito representa a percentagem de votos válidos recebida pelo partido, normalizada em relação ao distrito onde essa percentagem é maior. A tabela ao lado mostra os votos do partido em cada círculo.
- Em todos os mapas, a região fica realçada quando se passa o rato sobre ela.

Página Concelhos (extra)
- Indicadores: número de concelhos, concelhos com menor e maior abstenção e partido que ganhou mais concelhos.
- Mapa do partido mais votado em cada concelho. Ao clicar num concelho, a tabela mostra os respetivos resultados. Quando não há nenhum concelho selecionado, a tabela mostra quantos concelhos ganhou cada partido.
- Mapa de intensidade por partido nos concelhos, com uma lista dos concelhos onde o partido obteve maior percentagem.

Página Histórico (extra)
- Gráfico de linhas com a evolução dos oito partidos mais votados em 2022, 2024 e 2025.
- Gráfico de barras com a abstenção nacional em cada ano.
- Mapa do partido mais votado por distrito em cada ano, com um botão **Animar** que mostra os anos em sequência.
- Mapa da variação de um partido entre 2022 ou 2024 e 2025, em pontos percentuais (a azul quando subiu e a vermelho quando desceu).
- Tabela com a percentagem do partido em cada círculo e ano.

Página Estatísticas (extra)
- Gráfico de barras da abstenção por círculo, com a linha da abstenção nacional.
- Gráfico de barras dos votos de cada partido a nível nacional.
- Mapa de calor com a percentagem dos oito partidos mais votados em cada círculo.

Página Sunburst
- Gráfico circular com Portugal, partidos e distritos.
- Ao clicar num partido, o gráfico amplia essa secção; ao clicar no centro, volta à vista anterior.
- Tooltip com os votos e a percentagem.
- Código adaptado do exemplo de zoomable sunburst do Observable (https://observablehq.com/@d3/zoomable-sunburst).

Funções principais
- getPartyColors() — cores dos partidos.
- votosPorDistrito(distrito) — votos de todos os partidos num distrito.
- partyVotesByDistrict(partido) — votos de um partido em cada distrito.
- votosEm(fonte, local) — equivalente a votosPorDistrito, para os concelhos ou para um ano do histórico.
- criarMapa(geo, chave, estilo, tooltip, aoClicar) — cria um mapa Leaflet com distritos ou concelhos.


Cores

Cada partido tem uma cor associada (laranja para a AD, rosa para o PS, azul-escuro para o CH, entre outras). As cores mantêm-se nos mapas, tabelas e gráficos. No mapa de variação, usam-se o azul e o vermelho para indicar se a percentagem do partido subiu ou desceu.


Limitações

Os ficheiros GeoJSON abrangem apenas o continente. Por isso, os Açores, a Madeira e os círculos da emigração aparecem nas tabelas e nos gráficos, mas não nos mapas.
O histórico é apresentado por distrito, porque os resultados oficiais da CNE usados neste trabalho estão organizados por círculo eleitoral.
