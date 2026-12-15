# Casamento depois de 2021: regressão, gerações e escola

*Beatriz Pessôa · dezembro de 2026 · notebook: [notebooks/05_casamento_modelos.ipynb](../../notebooks/05_casamento_modelos.ipynb) · funções: [src/hazard.py](../../src/hazard.py)*

Continuação de [casamento_jovens.md](casamento_jovens.md). As três análises usam o MICS6 2022-23, que tem a data de cada casamento. Todos os números têm peso amostral e intervalo de 95% por bootstrap de conglomerados.

## Resumo

- **A queda do casamento de meninas depois de agosto de 2021 continua uma tendência que já vinha de antes.** Sem descontar a tendência, a taxa de primeiro casamento das meninas de 15-19 foi 17% menor no ano depois da tomada. Mas ela já caía cerca de 8% por ano desde 2017, e o ano depois de agosto de 2021 ficou exatamente na linha dessa queda (razão 1,02).
- **O padrão mudou de idade.** Descontada a tendência, aos 15-17 o casamento caiu mais entre as meninas rurais e pobres. Aos 18-19, subiu entre as urbanas e não pobres. Uma leitura possível é que parte dos casamentos passou para depois dos 18; outra, que ficou mais comum declarar uma idade maior. Os dados não separam as duas.
- **Cada geração casa mais tarde.** Casaram antes dos 18 41% das nascidas em 1993-97, 29% das nascidas em 1998-2002 e 19% das nascidas em 2003-07.
- **A mesma geração responde diferente em pesquisas diferentes.** As curvas de 2010 e 2022 não coincidem. Por isso não comparamos gerações entre pesquisas.
- **A frequência escolar das meninas de 15-19 caiu quase pela metade de 1400 para 1401** (de 24% para 13% aos 15 anos).
- **As meninas que estavam no secundário e saíram da escola em 1401 casaram mais do que as que continuaram.** Desde agosto de 2021, casaram 5,2% das que saíram e 1,7% das que continuaram. É uma associação, com poucos casos, e o casamento pode ter tirado a menina da escola, e não o contrário.

## 1. Regressão de risco: o que aconteceu depois de agosto de 2021?

**O método.**
- Cada menina contribui com os meses em que esteve **solteira e com 15-19 anos** entre agosto de 2017 e agosto de 2022: são 515 mil meses-pessoa e 3.160 casamentos.
- Uma regressão de Poisson estima quanto a **taxa de primeiro casamento** muda com cada característica.
- O resultado é uma **razão de taxas**: 0,80 quer dizer taxa 20% menor, e 1,20 quer dizer 20% maior.

![Regressão depois de 2021](figuras/regressao_depois_2021.png)

| Modelo | Termo | Razão de taxas (IC 95%) |
|---|---|---|
| A. sem tendência | depois de ago/2021 | 0,83 (0,74-0,92) |
| B. com tendência | depois de ago/2021, descontada a tendência | 1,02 (0,88-1,22) |
| B. com tendência | tendência, por ano | 0,92 (0,87-0,97) |
| B. com tendência | rural | 1,24 (1,10-1,43) |
| B. com tendência | 40% mais pobres | 1,26 (1,12-1,39) |

Mudança depois de agosto de 2021, descontada a tendência (modelo C, com interações):

| Grupo | Razão de taxas (IC 95%) |
|---|---|
| 15-17, urbana, não pobre | 1,04 (0,76-1,36) |
| 15-17, rural, não pobre | 0,88 (0,70-1,09) |
| 15-17, rural, pobre | 0,66 (0,53-0,88) |
| 18-19, urbana, não pobre | 1,59 (1,10-2,16) |
| 18-19, rural, pobre | 1,01 (0,82-1,24) |

Leitura:
- **Modelo A:** o ano depois da tomada teve menos casamentos de meninas.
- **Modelo B:** mas é o que se esperaria se a queda que vinha desde 2017 só continuasse. **Não há sinal de que a tomada tenha mudado a tendência** no primeiro ano, para o conjunto das meninas de 15-19.
- **Modelo C:** dentro dos grupos há movimentos diferentes. A queda aos 15-17 é maior entre as rurais pobres, e há aumento aos 18-19 entre as urbanas não pobres. São várias comparações ao mesmo tempo, então vale como pista, não como conclusão.
- **Ser rural ou pobre** aumenta a taxa de casamento em cerca de 25% cada, em todos os anos.

**Cuidados:**
- Área e riqueza são do domicílio **na entrevista**. Uma menina casada pode morar com a família do marido.
- Só há um ano depois da tomada.
- Casamentos de meninas não declarados (ou declarados com idade maior) baixam a taxa sem mudança real.

## 2. Com que idade cada geração casou (Kaplan-Meier)

![Curvas por geração](figuras/geracoes_kaplan_meier.png)

O método de Kaplan-Meier conta também as mulheres que ainda não casaram, até a idade que têm na entrevista. As curvas param quando restam menos de 300 mulheres observadas.

| Geração (nascidas em) | Casada aos 15 | Casada aos 18 | Casada aos 20 | Idade mediana ao casar |
|---|---|---|---|---|
| 1978-82 | 17,5 | 42,5 | 59,9 | 19,0 |
| 1983-87 | 15,9 | 44,6 | 63,3 | 18,8 |
| 1988-92 | 22,0 | 50,0 | 67,4 | 18,0 |
| 1993-97 | 16,0 | 41,1 | 57,5 | 19,3 |
| 1998-2002 | 10,2 | 29,3 | 44,8 | 21,0 |
| 2003-07 | 4,2 | 19,0 | – | – |

(MICS6. Para 2003-07, "aos 18" vem só das que já tinham 18 anos na entrevista.)

- **A mudança começa com as nascidas depois de 1993.** O casamento antes dos 18 cai de cerca de 45% para 29% e depois 19%, e a idade mediana sobe para 21 anos.
- **As nascidas em 1988-92 aparecem casando mais cedo** do que as gerações anteriores. Pode ser real ou erro de declaração da idade.
- **A mesma geração em 2010 e 2022:**
  - as nascidas em 1978-82 disseram 54% casadas aos 18 em 2010 e 43% em 2022;
  - as nascidas em 1988-92 disseram 36% e 50%.

  O erro vai **nos dois sentidos**. Isso reforça a decisão da Etapa 2: comparar a idade ao casar entre pesquisas não é confiável. Dentro do MICS6 a comparação entre gerações é mais segura, porque é o mesmo questionário.

## 3. Escola × casamento depois da proibição

![Frequência escolar 1400 e 1401](figuras/escola_1400_1401.png)

% de meninas que frequentaram a escola (todas as de 15-19, casadas ou não):

| Idade | Ano escolar 1400 (mar/2021) | Ano escolar 1401 (mar/2022) |
|---|---|---|
| 15 | 23,8 | 13,4 |
| 16 | 23,3 | 11,6 |
| 17 | 19,4 | 9,2 |
| 18 | 14,1 | 6,2 |
| 19 | 13,3 | 5,6 |

A frequência caiu pela metade em todas as idades. Mesmo em 1400, só uma em cada quatro meninas de 15 anos estudava.

![Escola e casamento](figuras/escola_casamento.png)

Entre as meninas **solteiras em agosto de 2021** (15-19 anos na entrevista), % que casou depois:

| Situação na escola | Desde ago/2021 | Desde mar/2022 | n |
|---|---|---|---|
| Fora da escola em 1400 | 8,6 (7,8-9,5) | 5,6 (4,9-6,2) | 9.077 |
| Primário em 1400 | 1,8 (0,3-3,7) | 0,3 (0,0-1,0) | 421 |
| Secundário em 1400, continuou em 1401 | 1,7 (0,5-3,2) | 1,3 (0,3-2,7) | 538 |
| Secundário em 1400, fora em 1401 | 5,2 (2,8-7,7) | 3,8 (1,7-6,2) | 798 |

Com controle de idade, área e riqueza, a regressão compara cada grupo com as meninas que estavam fora da escola, usando os casamentos desde março de 2022:
- as que **continuaram** no secundário tiveram taxa 68% menor (razão 0,32, IC 0,08-0,66);
- as que **saíram** ficaram parecidas com as que já estavam fora da escola (0,86, IC 0,41-1,52).

Leitura:
- As meninas que saíram do secundário passaram a casar **no ritmo das que não estudavam**, e não no das que continuaram.
- **Não prova que a proibição causou casamentos.** Três motivos:
  - a menina pode ter saído da escola **porque** ia casar;
  - quem continuou estudando em 1401 pode ser de família ou província diferente (algumas províncias mantiveram o secundário aberto, e há escolas religiosas e particulares);
  - são poucos casamentos nesses grupos, por isso os intervalos são largos.
- Usar só os casamentos desde março de 2022 reduz o primeiro problema: a situação escolar de 1401 já estava definida antes deles.

## O que entra na apresentação

1. **A regressão** (parte 1), no lugar do calendário simples: "o primeiro ano depois da tomada seguiu a tendência de queda que já existia; não há sinal de aumento do casamento de meninas".
2. **As curvas por geração** (parte 2, painel da esquerda): o gráfico mais claro da mudança de longo prazo.
3. **Escola × casamento** (parte 3), como ponte com o eixo de educação, sempre com a ressalva de associação.
