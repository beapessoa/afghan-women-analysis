# Eixo casamento: as jovens nos três anos e o retrato de 2015

*Beatriz Pessôa · dezembro de 2026 · notebook: [notebooks/02_casamento.ipynb](../../notebooks/02_casamento.ipynb) · variáveis do DHS: [src/dhs_context.py](../../src/dhs_context.py)*

Eixo complementar ao modelo de parto. A **parte A** compara o casamento das jovens em 2010-11 (MICS4), 2015 (AfDHS) e 2022-23 (MICS6). A **parte B** usa o que só o AfDHS 2015 perguntou para mostrar como era a vida das mulheres casadas antes do Talibã. Todas as contas têm peso amostral e intervalo de 95% por bootstrap de conglomerados.

## Resumo

- **O casamento antes dos 18 caiu:** entre as mulheres de 20-24, foi de 40% (2010) para 35% (2015) e 29% (2022). São casamentos anteriores a agosto de 2021.
- **No primeiro ano depois de agosto de 2021, o casamento de meninas não subiu.** A taxa caiu, mas no ritmo da queda que já vinha desde 2017.
- **A queda de 2015 para 2022 veio das mais ricas e urbanas.** Em 2022, 44% das mais pobres casaram antes dos 18, contra 18% das mais ricas.
- **Em 2015, a norma de violência era quase universal:** 80% das mulheres casadas achavam justificado o marido bater em pelo menos uma situação (94% em 2010).
- **O marido decidia sozinho** sobre a saúde dela em 44% dos casos. Metade das noras do chefe não participava de nenhuma decisão.
- **51% relataram violência física ou sexual do marido,** 46% nos últimos 12 meses. Só 21% buscaram ajuda.
- **O tipo de casamento separa pouco:** poligamia soma 5 a 7 pontos em controle e violência, e casar antes dos 18 não se correlaciona com nada. Escolaridade e violência entre os pais separam muito mais.

## Por que o casamento não vira uma nota (TRI)

Os 4 itens comuns às três pesquisas (casou antes dos 18, marido 10+ anos mais velho, poligamia, nora do chefe) **não medem uma mesma coisa** (alfa KR-20 de 0,02 a 0,06). Por isso o eixo é apresentado item a item. O teste está em [etapa2/casamento_diagnostico.md](../etapa2/casamento_diagnostico.md).

Dois achados do teste orientam este relatório:
- "nora do chefe" é **fase da vida** (cerca de 30% aos 25-29, 1% aos 45-49);
- a **mesma geração** relata idades ao casar diferentes em pesquisas diferentes, então só comparamos as **jovens**, cujo casamento é recente.

# Parte A: casamento nos três anos

## 1. As jovens nos três anos

![Casamento das jovens nos três anos](figuras/jovens_tres_anos.png)

% (intervalo de 95%). O denominador inclui todas as mulheres da idade; no DHS, as nunca casadas voltam pelo fator `awfactt` e as casadas de 15-19 vêm da lista de moradores.

| Indicador | 2010 (MICS4) | 2015 (DHS) | 2022 (MICS6) |
|---|---|---|---|
| Casou antes dos 18, mulheres de 20-24 | 40,3 (37,7-42,9) | 34,8 (33,4-36,3) | 28,7 (27,5-30,0) |
| Casou antes dos 15, mulheres de 20-24 | 14,7 (13,0-16,5) | 8,8 (7,7-9,8) | 9,6 (8,8-10,5) |
| Casada hoje, meninas de 15-17 | 9,0 (7,4-10,7) | 6,7 (5,7-7,7) | 7,6 (6,6-8,7) |
| Casada hoje, meninas de 15-19 | 19,8 (17,9-21,8) | 16,9 (15,8-18,0) | 16,4 (15,3-17,4) |

- Quem tinha 20-24 anos em 2022 fez 18 anos entre 2016 e 2020: **os casamentos são anteriores a agosto de 2021**.
- Parte da queda de "antes dos 18" pode ser de medida: a idade ao casar relatada desliza entre pesquisas. "Casada hoje" não tem esse problema.

**E depois de agosto de 2021?** Com as datas de casamento do MICS6:
- a taxa de primeiro casamento das meninas de 15-19 foi 17% menor no ano seguinte à tomada;
- mas ela já caía cerca de 8% ao ano desde 2017. Descontada essa tendência, **não há mudança** (razão de taxas 1,02; IC 0,88-1,22);
- é um ano só, e o casamento infantil pode estar sendo menos declarado.

## 2. Quem casa cedo: área e riqueza

![Casou antes dos 18 por área e riqueza](figuras/desigualdade_antes18.png)

Casou antes dos 18, mulheres de 20-24, % (intervalo de 95%):

| Grupo | 2010 | 2015 | 2022 |
|---|---|---|---|
| Urbana | 30,0 (26,9-33,1) | 30,9 (27,8-34,2) | 20,2 (17,8-23,0) |
| Rural | 42,8 (39,5-45,7) | 36,4 (34,8-37,9) | 31,9 (30,3-33,3) |
| Q1 (mais pobres) | 55,2 (48,6-61,7) | 40,7 (37,7-43,9) | 43,6 (40,9-46,7) |
| Q5 (mais ricas) | 30,9 (27,8-34,4) | 28,9 (25,9-32,4) | 17,5 (15,2-19,8) |

- **Dentro de cada ano,** as mais pobres e as rurais casam mais cedo. É a comparação mais confiável: o questionário é o mesmo para todas.
- **De 2015 para 2022,** a queda veio das mais ricas e das urbanas (cerca de −11 pontos). Entre as mais pobres, não caiu.
- 2015 tem diferenças menores, talvez porque a amostra do DHS deixou de fora áreas inseguras.

## 3. Quem está casada em 2022

![Casadas por grupo em 2022](figuras/casadas_por_grupo_2022.png)

| % casadas hoje (MICS6) | 15-19 | 20-24 |
|---|---|---|
| Todas | 16,4 | 56,9 |
| Rural / urbana | 17,6 / 13,1 | 59,8 / 48,9 |
| Q1 (mais pobres) / Q5 (mais ricas) | 21,1 / 13,7 | 67,2 / 49,4 |
| Sem escolaridade / secundário ou mais | 21,1 / 9,4 | 63,8 / 43,1 |

- As casadas se concentram entre as mais pobres, rurais e sem escolaridade.
- É **associação**: a menina casada sai da escola, e riqueza e área andam juntas.
- Comparar casadas com solteiras é, em boa parte, comparar mulheres mais pobres com mais ricas.

# Parte B: retrato de 2015

Só o AfDHS 2015 perguntou. Não mede a mudança depois de 2021: mostra **como era a vida das mulheres casadas antes**.

Regras ([docs/temas_so_dhs_PT.pdf](../../docs/temas_so_dhs_PT.pdf)):
- controle e violência usam o peso do módulo (`d005`), só entrevistas em privado;
- violência nunca por província;
- grupos com menos de 25 mulheres não aparecem;
- "relataram": o nível real provavelmente é maior.

São 29.461 mulheres já casadas, 21.324 no módulo de violência. Intervalos de todos os números em [dhs2015_nacional.csv](dhs2015_nacional.csv).

## 4. Normas: justifica bater na esposa (2010 → 2015)

![Normas 2010 e 2015](figuras/normas_2010_2015.png)

- Caiu em todas as situações, e "pelo menos uma" foi de 94% para 80%.
- É o único tema da parte B com duas medidas (o MICS4 fez as mesmas perguntas). O MICS6 não perguntou.

![Normas por grupo](figuras/normas_por_grupo.png)

- A queda aparece em todos os grupos (7 a 15 pontos). Mesmo entre as mais ricas, urbanas e com secundário, são 73-74% em 2015.

## 5. Quem decide no domicílio

![Quem decide](figuras/decisoes_quem_decide.png)

| Decisão | Ela sozinha | Ela e o marido | O marido sozinho | Outra pessoa |
|---|---|---|---|---|
| A própria saúde | 5 | 43 | 44 | 8 |
| Compras grandes | 2 | 40 | 46 | 12 |
| Visitas à família dela | 6 | 48 | 33 | 13 |
| O dinheiro que o marido ganha | 2 | 31 | 62 | 5 |

![Decisões por grupo](figuras/decisoes_por_grupo.png)

- **Posição no domicílio é a maior diferença:** não participam de nenhuma decisão 50% das noras do chefe, 31% das esposas do chefe e 10% das chefes.
- **Idade:** 46% das de 15-19 não participam de nenhuma decisão, contra 27% das de 45-49.
- **Escolaridade:** participam das três decisões 45% das que têm secundário e 31% das sem escolaridade.

## 6. Barreiras para ir ao médico

![Barreiras](figuras/barreiras.png)

- 89% têm pelo menos um grande problema para ir ao médico.
- **Precisar de permissão (51%) e não querer ir sozinha (70%)** são barreiras de controle, não de distância ou dinheiro. É a ponte mais direta com o modelo de parto.
- Precisar de permissão vai de 54% (sem escolaridade) a 28% (secundário), e de 55% (rural) a 35% (urbana).

## 7. Controle do marido

![Controle](figuras/controle.png)

- 60% relataram ciúme se ela fala com outros homens; 35%, que ele insiste em saber onde ela está; 25%, acusação de infidelidade.
- 23% relataram três ou mais comportamentos de controle.
- 89% têm medo do marido pelo menos às vezes, e 37% quase sempre.

## 8. Violência do marido

![Tipos de violência](figuras/violencia_tipos.png)

- 51% relataram violência física ou sexual alguma vez, e **46% nos últimos 12 meses**: a violência é atual, não só do passado.
- 18% relataram violência física grave (chutes, estrangulamento, arma).

![Violência por grupo](figuras/violencia_por_grupo.png)

- **Violência que passa de geração:** 70% das mulheres cujo pai batia na mãe relataram violência física ou sexual, contra 35% das outras. É a maior diferença do módulo.
- Cai de 54% (sem escolaridade) para 32% (secundário), e de 54% (mais pobres) para 39% (mais ricas).
- Sobe com a idade (31% aos 15-19, 62% aos 45-49), em parte porque as mais velhas estão casadas há mais tempo.

![Depois da violência](figuras/violencia_depois.png)

- Entre as que relataram violência física ou sexual: 26% tiveram lesão, 20% contaram para alguém, 21% buscaram ajuda.
- Em 7% das entrevistas do módulo, o marido apareceu e interrompeu: mais um motivo para ler esses números como mínimo.

## 9. Trabalho e bens

![Trabalho e bens](figuras/trabalho_bens.png)

- Só 12% trabalham, e 8% recebem em dinheiro.
- 39% têm casa e 25% têm terra, quase sempre junto com alguém.

## 10. Ponte com o casamento

![Controle e violência pelo tipo de casamento](figuras/ponte_controle_violencia.png)
![Decisões e permissão pelo tipo de casamento](figuras/ponte_decisoes.png)

| | Controle (3+) | Violência física ou sexual | Não decide nada |
|---|---|---|---|
| Casou antes dos 15 | 27 | 50 | 34 |
| Casou com 18 ou mais | 22 | 51 | 37 |
| Marido tem outra esposa | 28 | 56 | 43 |
| Marido não tem outra esposa | 22 | 50 | 36 |
| Nora do chefe | 20 | 42 | 50 |
| Esposa do chefe | 24 | 54 | 31 |

- **Poligamia** é o que mais anda junto com controle, violência e falta de decisão (+5 a +7 pontos).
- **Casar antes dos 15** aumenta o controle, mas não a violência relatada.
- **Morar com a família do marido (nora)** tira a mulher das decisões, mas mistura idade: as noras são mais jovens.

![Correlações](figuras/correlacoes.png)

- **Controle, medo e violência formam um bloco** (correlações de 0,20 a 0,37).
- **Sem escolaridade e rural** andam com precisar de permissão para ir ao médico (0,17) e com violência (0,11-0,13).
- **Casar antes dos 18 não se correlaciona com nada** (abaixo de 0,04). Entre as que já são casadas, a idade ao casar quase não separa as condições de vida, o que confirma o teste da TRI por outro caminho.

## Limites

- **Parte A:** a idade ao casar relatada muda entre pesquisas; o pós-2021 é um ano só; o casamento infantil pode estar sendo menos declarado.
- **Parte B:** um ano só; autorrelato (violência e controle subestimados); a amostra de 2015 deixou de fora áreas inseguras.
- **Em tudo:** associação, não causa. Escolaridade, riqueza, área e idade andam juntas.
