# Casamento: conferência, desigualdade, normas, retrato de 2015 e quem está casada em 2022

*Beatriz Pessôa · dezembro de 2026 · notebook: [notebooks/04_casamento_grupos_e_contexto.ipynb](../../notebooks/04_casamento_grupos_e_contexto.ipynb)*

Continuação de [casamento_jovens.md](../trilha_jovem/casamento_jovens.md). Todos os números têm peso amostral e intervalo de 95% por bootstrap de conglomerados. Os intervalos estão nos CSVs desta pasta.

## Resumo

- **Os nossos números batem com os oficiais.** Para o DHS 2015 e o MICS6, 22 indicadores coincidem até a primeira casa decimal (casamento infantil, normas, decisões, controle e violência). Bens no DHS e os números citados do MICS4 ficam a até 0,4 ponto.
- **O casamento antes dos 18 caiu mais entre as ricas e as urbanas.** Em 2022, entre as mulheres de 20-24, 44% das mais pobres casaram antes dos 18, contra 18% das mais ricas. A distância entre os dois grupos foi de 12 pontos em 2015 para 26 em 2022.
- **A aceitação de bater na esposa caiu muito de 2010 para 2015.** Achar justificado em pelo menos uma situação foi de 94% para 80% das já casadas. O MICS6 não pergunta isso, então não sabemos o que aconteceu depois.
- **Retrato de 2015:** um terço das casadas participava das três decisões do domicílio, e um terço de nenhuma. Metade das já casadas já sofreu violência física ou sexual do marido.
- **Quem está casada em 2022:** meninas mais pobres, rurais e sem escolaridade estão mais casadas. A escolaridade pode ser tanto causa quanto consequência do casamento.

## 1. Conferência com os números oficiais

Fontes: API do DHS Program (tabelas do relatório FR323 do AfDHS 2015), UNICEF Data Warehouse (MICS6) e UNFPA Afeganistão (texto citando o MICS4).

| Pesquisa | Indicadores | Diferença |
|---|---|---|
| AfDHS 2015 | casamento infantil (2), normas (6), decisões (5), controle (3), violência (3) | 0,0 em todos |
| AfDHS 2015 | tem casa, tem terra | 0,3 e 0,4 ponto (o relatório põe quem não respondeu no denominador) |
| MICS6 2022-23 | antes dos 18, antes dos 15, casada hoje aos 15-19 | 0,0 |
| MICS4 2010-11 | "mais de 46%" antes dos 18; "mais de 15%" antes dos 15 | 46,4% e 15,1% |

Isso quer dizer que as nossas definições (quem entra no denominador, como tratar "não sabe", os pesos) são as mesmas dos relatórios.

Duas definições que a conferência fixou:
- **Normas:** o relatório do DHS usa todas as mulheres **já casadas** (o arquivo inteiro), e não só as casadas hoje. Usamos o mesmo universo no MICS4.
- **Decisões:** "participa das três decisões" bate com o indicador *final say in all of the decisions* (32,6%). O DHS também publica 37,9% com outra definição.

## 2. Desigualdade no casamento antes dos 18 (mulheres de 20-24)

% (intervalo de 95%):

| Grupo | 2010 | 2015 | 2022 |
|---|---|---|---|
| Urbana | 30,0 (26,9-33,1) | 30,9 (27,8-34,2) | 20,2 (17,8-23,0) |
| Rural | 42,8 (39,5-45,7) | 36,4 (34,8-37,9) | 31,9 (30,3-33,3) |
| Quintil 1 (mais pobres) | 55,2 (48,6-61,7) | 40,7 (37,7-43,9) | 43,6 (40,9-46,7) |
| Quintil 3 | 42,4 (37,6-46,8) | 32,8 (29,2-36,2) | 28,8 (26,6-31,3) |
| Quintil 5 (mais ricas) | 30,9 (27,8-34,4) | 28,9 (25,9-32,4) | 17,5 (15,2-19,8) |
| **Diferença rural − urbana** | 12,8 | 5,5 | 11,7 |
| **Diferença pobres − ricas** | 24,3 | 11,8 | 26,1 |

Leitura:
- **Dentro de cada ano,** as mais pobres e as rurais casam mais cedo. Essa comparação é a mais confiável, porque todos os grupos responderam ao mesmo questionário.
- **De 2015 para 2022,** a queda veio quase toda das mais ricas e das urbanas (−11 e −11 pontos). Entre as mais pobres não houve queda (40,7 → 43,6, com intervalos que se cruzam).
- **Lembrete de tempo:** são casamentos anteriores a agosto de 2021 (mulheres que fizeram 18 anos entre 2016 e 2020).
- **2015 parece fora da curva** (distâncias menores). Pode ser a amostra do DHS, que deixou de fora áreas inseguras, ou o fator `awfactw`. Por isso a leitura principal é dentro de cada ano, e não a evolução da distância.

## 3. Normas: acha justificado o marido bater na esposa (2010 × 2015)

% das já casadas de 15-49 (intervalo de 95%):

| Se a esposa... | 2010 | 2015 |
|---|---|---|
| sai sem avisar | 82,1 (80,3-83,7) | 66,9 (65,4-68,3) |
| descuida dos filhos | 64,3 (60,9-67,4) | 48,4 (46,8-50,0) |
| discute com o marido | 81,1 (79,4-82,5) | 59,2 (57,3-61,1) |
| recusa sexo | 53,5 (50,9-55,9) | 33,4 (32,1-34,7) |
| queima a comida | 33,7 (30,7-36,2) | 18,2 (16,7-19,7) |
| **pelo menos uma** | **93,9 (92,8-94,8)** | **80,2 (79,0-81,4)** |

- A queda aparece nas cinco situações, de 15 a 22 pontos em cada uma.
- **A série para em 2015.** O MICS6 não tem esse módulo, então ela mostra a tendência **antes** do Talibã.
- É opinião declarada. Parte da queda pode ser a mulher passar a dar a resposta "esperada".

## 4. Retrato do DHS 2015 (só contexto, sem comparação)

| Bloco | Indicador | % |
|---|---|---|
| Decisões (casadas hoje) | participa da decisão sobre a própria saúde | 47,6 |
| | participa das compras grandes | 42,1 |
| | participa das visitas à família | 53,7 |
| | participa das três | 32,6 |
| | não participa de nenhuma | 36,1 |
| Controle do marido (já casadas, módulo de violência) | ciúme se ela fala com outros homens | 60,1 |
| | insiste em saber onde ela está | 35,2 |
| | três ou mais comportamentos de controle | 23,0 |
| Violência do marido, alguma vez | emocional | 37,3 |
| | física ou sexual | 50,8 |
| | qualquer uma | 55,5 |
| Bens e trabalho (já casadas) | tem casa, sozinha ou junto | 39,0 |
| | tem terra, sozinha ou junto | 25,2 |
| | trabalhou nos últimos 12 meses | 13,2 |

"Participa" = decide sozinha ou com o marido. Controle e violência usam o peso do módulo de violência doméstica (`d005`), só entre as mulheres sorteadas e entrevistadas em privacidade (`v044 = 1`).

## 5. Pergunta da Maria Clara: quem está casada em 2022?

% casadas hoje no MICS6 (intervalo de 95%):

| Grupo | 15-19 | 20-24 |
|---|---|---|
| Todas | 16,4 (15,3-17,4) | 56,9 (55,2-58,4) |
| Urbana | 13,1 (11,1-14,9) | 48,9 (45,8-52,8) |
| Rural | 17,6 (16,2-19,0) | 59,8 (58,2-61,5) |
| Mais pobres (Q1) | 21,1 (18,3-23,7) | 67,2 (64,2-70,0) |
| Mais ricas (Q5) | 13,7 (11,6-15,6) | 49,4 (46,0-52,6) |
| Sem escolaridade | 21,1 (19,6-22,6) | 63,8 (61,9-65,8) |
| Primário | 15,2 (12,2-17,7) | 57,8 (54,3-61,6) |
| Secundário ou mais | 9,4 (8,0-10,5) | 43,1 (40,4-45,5) |

Leitura:
- O estado civil se concentra entre as mais pobres, as rurais e as sem escolaridade. A escolaridade é a maior diferença: aos 15-19, 21% das sem escolaridade estão casadas, contra 9% das com secundário.
- **Isso é associação, não causa.** A escolaridade pode ser consequência do casamento (a menina casada sai da escola). Riqueza e área andam juntas, então uma linha não "controla" a outra.
- **Para a pergunta "quem é mais livre":** esta tabela não responde. Ela só mostra que comparar casadas com solteiras é, em boa parte, comparar mulheres mais pobres e menos escolarizadas com mais ricas e escolarizadas. Qualquer comparação de perfis precisa levar isso em conta.

## O que entra na apresentação

- **Resultado principal:** a desigualdade dentro de cada ano (parte 2) e as normas 2010 × 2015 (parte 3), junto com os indicadores das jovens e o calendário do MICS6 (relatório anterior).
- **Contexto:** o retrato de 2015 (parte 4).
- **Métodos:** a conferência com os números oficiais (parte 1), em uma frase: "nossos números reproduzem os relatórios oficiais".
- **Para a discussão com a Maria Clara:** a parte 5.
