# O que só o DHS 2015 mostra: a vida das mulheres casadas antes de 2021

*Beatriz Pessôa · dezembro de 2026 · notebook: [notebooks/04_dhs2015_exploracao.ipynb](../../notebooks/04_dhs2015_exploracao.ipynb) · variáveis: [src/dhs_context.py](../../src/dhs_context.py)*

O AfDHS 2015 fez perguntas que o MICS6 2022-23 não fez: quem decide no domicílio, controle e violência do marido, barreiras para ir ao médico, trabalho e bens. Elas não medem a mudança depois de 2021, mas mostram **como era a vida das mulheres casadas antes**. As normas sobre bater na esposa são a exceção: o MICS4 2010-11 fez as mesmas perguntas, então dá para ver a tendência de 2010 a 2015.

Regras ([docs/temas_so_dhs_PT.pdf](../../docs/temas_so_dhs_PT.pdf)):
- só porcentagens ponderadas;
- controle e violência usam o peso do módulo de violência (`d005`), só entre as mulheres entrevistadas em privado;
- grupos com menos de 25 mulheres não aparecem;
- violência nunca por província;
- escrevemos "relataram": o nível real provavelmente é maior.

Todas as mulheres do DHS já foram casadas (15-49 anos): são 29.461, das quais 21.324 estão no módulo de violência. Os intervalos de 95% dos números nacionais estão em [nacional.csv](nacional.csv).

## Resumo

- **Normas:** achar justificado o marido bater em pelo menos uma situação caiu de 94% (2010) para 80% (2015). A queda aparece em todos os grupos, mas o nível ficou alto em todos.
- **Decisões:** o marido decide sozinho sobre a saúde dela em 44% dos casos, e sobre o dinheiro dele em 62%. Um terço das casadas não participa de nenhuma das três decisões. Entre as **noras do chefe**, que moram com a família do marido, é metade.
- **Barreiras:** 51% dizem que precisar de permissão para ir ao médico é um grande problema, e 70% que não querer ir sozinha também é.
- **Controle e medo:** 60% relataram ciúme do marido se elas falam com outros homens, e 37% têm medo dele quase sempre.
- **Violência:** 51% relataram violência física ou sexual do marido alguma vez, e 46% nos últimos 12 meses. Só 21% das que sofreram buscaram ajuda.
- **Violência que passa de geração:** entre as mulheres cujo pai batia na mãe, 70% relataram violência física ou sexual, contra 35% das outras.
- **Ponte com o casamento:** casar antes dos 15 e ter marido com outra esposa andam junto com mais controle e violência, mas as diferenças são pequenas (4 a 7 pontos). A escolaridade separa muito mais.

## 1. Normas: justifica bater na esposa (2010 → 2015)

![Normas 2010 e 2015](figuras/normas_2010_2015.png)

| Se a esposa... | 2010 | 2015 |
|---|---|---|
| sai sem avisar | 82 | 67 |
| discute com o marido | 81 | 59 |
| descuida dos filhos | 64 | 48 |
| recusa sexo | 54 | 33 |
| queima a comida | 34 | 18 |
| **pelo menos uma** | **94** | **80** |

![Normas por grupo](figuras/normas_por_grupo.png)

- A queda aparece em todos os grupos, de 7 a 15 pontos. As mais ricas, as urbanas e as com secundário aceitam menos, mas mesmo entre elas são 73-74% em 2015.
- O MICS6 não perguntou, então a série para em 2015.

## 2. Quem decide no domicílio (casadas hoje)

![Quem decide](figuras/decisoes_quem_decide.png)

| Decisão | Ela sozinha | Ela e o marido | O marido sozinho | Outra pessoa |
|---|---|---|---|---|
| A própria saúde | 5 | 43 | 44 | 8 |
| Compras grandes | 2 | 40 | 46 | 12 |
| Visitas à família dela | 6 | 48 | 33 | 13 |
| O dinheiro que o marido ganha | 2 | 31 | 62 | 5 |

![Decisões por grupo](figuras/decisoes_por_grupo.png)

- **Idade:** a participação cresce com a idade. Aos 15-19, 46% não participam de nenhuma decisão; aos 45-49, 27%.
- **Posição no domicílio:** é a maior diferença. Não participam de nenhuma decisão 50% das noras do chefe, 31% das esposas do chefe e 10% das que são chefe do domicílio.
- **Escolaridade:** participam das três decisões 45% das que têm secundário, contra 31% das sem escolaridade.
- **Riqueza:** não segue uma linha. As mais pobres participam mais (41% das três), talvez porque moram mais em domicílios só do casal.

## 3. Barreiras para ir ao médico

![Barreiras](figuras/barreiras.png)

- 89% têm pelo menos um grande problema para ir ao médico.
- **Permissão (51%) e não querer ir sozinha (70%)** são barreiras de controle, não de distância ou dinheiro.
- Precisar de permissão cai de 54% (sem escolaridade) para 28% (secundário), e de 55% (rural) para 35% (urbana).

![Barreiras por grupo](figuras/barreiras_por_grupo.png)

## 4. Controle do marido

![Controle](figuras/controle.png)

- **Comportamentos relatados:**
  - ciúme se ela fala com outros homens: 60%;
  - insiste em saber onde ela está: 35%;
  - acusa de infidelidade: 25%;
  - não deixa ver as amigas: 20%;
  - limita o contato com a família dela: 11%.
- 23% relataram três ou mais desses comportamentos.
- 89% têm medo do marido pelo menos às vezes, e 37% quase sempre.

![Quantos comportamentos](figuras/controle_quantos.png)
![Controle por grupo](figuras/controle_por_grupo.png)

## 5. Violência do marido

![Tipos de violência](figuras/violencia_tipos.png)

| Tipo | Alguma vez | Últimos 12 meses |
|---|---|---|
| Emocional | 37 | 34 |
| Física | 50 | |
| Física grave (chutes, estrangulamento, arma) | 18 | |
| Sexual | 7 | |
| Física ou sexual | 51 | 46 |
| Qualquer uma | 56 | |

- **A violência é atual, não só do passado:** quase todas as que relataram violência física ou sexual alguma vez também relataram nos últimos 12 meses (46 de 51).
- **Idade:** aos 15-19, 31% relataram violência física ou sexual; aos 45-49, 62%. Parte disso é tempo de casamento: as mais velhas estão casadas há mais anos.
- **Escolaridade e riqueza:** a violência física ou sexual cai de 54% (sem escolaridade) para 32% (secundário), e de 54% (mais pobres) para 39% (mais ricas).
- **Geração:** 70% das mulheres cujo pai batia na mãe relataram violência física ou sexual, contra 35% das outras. É a maior diferença de todo o módulo.

![Violência por grupo](figuras/violencia_por_grupo.png)

- **Depois da violência,** entre as que relataram violência física ou sexual:
  - 26% tiveram lesão;
  - 20% contaram para alguém;
  - 21% buscaram ajuda.

![Depois da violência](figuras/violencia_depois.png)

- **Qualidade da medida:** em 7% das entrevistas do módulo, o marido apareceu e interrompeu. É mais um motivo para ler esses números como mínimo.

## 6. Trabalho e bens

![Trabalho e bens](figuras/trabalho_bens.png)

- Só 12% trabalham, e 8% recebem em dinheiro.
- Entre as casadas que recebem em dinheiro, 75% participam da decisão sobre o próprio salário.
- 39% têm casa e 25% têm terra, sozinhas ou junto com alguém, quase sempre junto.

![Trabalho por grupo](figuras/trabalho_por_grupo.png)

## 7. Ponte com o eixo casamento

![Controle e violência pelo tipo de casamento](figuras/ponte_controle_violencia.png)

| | Controle (3+) | Violência física ou sexual | Não decide nada |
|---|---|---|---|
| Casou antes dos 15 | 27 | 50 | 34 |
| Casou com 15-17 | 23 | 51 | 36 |
| Casou com 18 ou mais | 22 | 51 | 37 |
| Marido tem outra esposa | 28 | 56 | 43 |
| Marido não tem outra esposa | 22 | 50 | 36 |
| Nora do chefe | 20 | 42 | 50 |
| Esposa do chefe | 24 | 54 | 31 |

![Decisões e permissão pelo tipo de casamento](figuras/ponte_decisoes.png)
![Normas e trabalho pelo tipo de casamento](figuras/ponte_normas_trabalho.png)

- **Poligamia** é a característica do casamento que mais anda junto com controle, violência e falta de decisão (+5 a +7 pontos).
- **Casar antes dos 15** aumenta o controle (27% contra 22%), mas não a violência relatada.
- **Morar com a família do marido (nora)** tira a mulher das decisões (50% sem nenhuma), mas ela relata menos violência do marido. As noras são mais jovens e casadas há menos tempo, então isso mistura idade.
- **A diferença de idade do marido** quase não muda nada.
- Comparando com a parte 5, **o tipo de casamento separa menos do que a escolaridade e a violência entre os pais**.

## 8. Como tudo se relaciona

![Correlações](figuras/correlacoes.png)

Correlação ponderada entre os indicadores, só para as casadas hoje do módulo de violência:
- **Controle, medo e violência formam um bloco:** violência × medo quase sempre 0,37, violência × controle 0,31, controle × medo 0,20.
- **Justificar bater** anda com esse bloco (0,12-0,17), mas pouco com pobreza e área.
- **Sem escolaridade e rural** andam com precisar de permissão para ir ao médico (0,17) e com violência (0,11-0,13).
- **Casar antes dos 18 não se correlaciona com nada** (todas as correlações abaixo de 0,04). Entre mulheres que já são casadas, a idade ao casar quase não separa as condições de vida. Isso confirma, por outro caminho, o que a Etapa 2 achou: as perguntas de casamento não medem uma coisa só.

## Limites

- **Um ano só:** nada aqui mede a mudança depois de 2021.
- **Autorrelato:** violência e controle provavelmente estão subestimados.
- **Associação, não causa:** escolaridade, riqueza, área e idade andam juntas.
- **Amostra do DHS:** deixou de fora áreas inseguras em 2015.
