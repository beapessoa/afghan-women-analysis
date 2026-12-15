# Etapa 2 — Diagnóstico do casamento

*Beatriz Pessôa · dezembro de 2026 · notebook: [notebooks/arquivo/etapa2_casamento_tri.ipynb](../../notebooks/arquivo/etapa2_casamento_tri.ipynb) · código: [src/diagnostics.py](../../src/diagnostics.py)*

## Resumo

**O casamento não vira uma nota única (θ).** Os 4 itens-âncora não medem a mesma coisa: o alfa (KR-20) fica entre 0,02 e 0,06 nas três pesquisas, e `nora_do_chefe` anda no sentido contrário dos outros. Pelo critério do plano (pelo menos 3 itens coerentes), o eixo **não segue para a TRI**. Ele é apresentado **item a item**, com as ressalvas de medida abaixo. É o caminho previsto no plano para esse caso.

Todas as contas usam o peso amostral e as **atualmente casadas de 25 a 49 anos** (10.767 em 2010, 20.839 em 2015 e 20.722 em 2022), o grupo em que os 4 itens existem.

## 1. As quatro checagens

**Prevalência (%).** Nenhum item fica fora da faixa de 5% a 95%.

| Item | 2010 | 2015 | 2022 |
|---|---|---|---|
| Casou antes dos 18 | 50,4 | 46,4 | 46,1 |
| Casou antes dos 15 | 20,5 | 14,2 | 17,7 |
| Marido 10+ anos mais velho | 30,1 | 20,1 | 25,0 |
| Nora do chefe do domicílio | 10,4 | 15,9 | 13,8 |
| Poligamia | 8,5 | 7,8 | 10,3 |

**Coerência e unidimensionalidade.** Os itens quase não se correlacionam.

| | 2010 | 2015 | 2022 |
|---|---|---|---|
| Alfa (KR-20), 4 itens | 0,06 | 0,02 | 0,06 |
| Alfa, 3 itens (sem nora) | 0,19 | 0,18 | 0,24 |
| Alfa, poligamia + diferença de idade | 0,25 | 0,35 | 0,36 |
| % explicado pelo 1º fator, 4 itens | 32 | 34 | 35 |

Com 4 itens independentes, o 1º fator explicaria 25%. Para uma escala, o esperado seria alfa de 0,6 ou mais.

**Razão de chances entre pares.** Acima de 1, os itens andam juntos. Essa medida não depende de o item ser raro.

| Par | 2010 | 2015 | 2022 |
|---|---|---|---|
| Poligamia × diferença de idade | 3,1 | 5,1 | 4,5 |
| Antes dos 18 × diferença de idade | 1,6 | 1,5 | 1,8 |
| Antes dos 18 × poligamia | 1,1 | 0,8 | 1,0 |
| Antes dos 18 × nora | 0,6 | 0,8 | 0,6 |
| Diferença de idade × nora | 0,3 | 0,2 | 0,2 |
| Poligamia × nora | 0,4 | 0,3 | 0,3 |

Só um par é forte e estável: **mulheres com marido 10+ anos mais velho têm de 3 a 5 vezes mais chance de estar num casamento polígamo**. Casar antes dos 18 se liga pouco à diferença de idade e nada à poligamia.

**Ordem.** O ranking dos itens é o mesmo em 2010 e 2022. Em 2015, "nora" passa à frente de "antes dos 15" (Spearman 0,9).

## 2. Por que a nora anda ao contrário: é fase da vida

| Nora do chefe (%) | 25-29 | 30-34 | 35-39 | 40-44 | 45-49 |
|---|---|---|---|---|---|
| 2010 | 21,3 | 10,8 | 6,0 | 2,1 | 1,4 |
| 2015 | 30,7 | 19,3 | 10,0 | 4,2 | 1,2 |
| 2022 | 26,3 | 14,6 | 8,0 | 4,3 | 1,7 |

Morar na casa dos sogros é o começo do casamento: cai de um quarto a um terço aos 25-29 para quase zero aos 45-49. O item mede **estrutura do domicílio e idade**, não desvantagem no casamento. Por isso se opõe à diferença de idade e à poligamia, que são mais comuns entre as mais velhas. Comparações entre anos precisam ser feitas por faixa de idade.

Quando o sogro morre e um cunhado vira chefe, a mulher deixa de ser "nora" no registro, mas continua com a família do marido. Juntando nora e cunhada (código 9, que só o MICS tem), fica 13,3% em 2010 e 19,3% em 2022. No DHS, nora ou "outro parente" dá 20,1%. **"Mora com a família do marido" fica perto de 20% em 2015 e em 2022.**

## 3. Os três suspeitos

### 3.1 Idade ao casar: a mesma geração responde diferente

As mesmas gerações, nas três pesquisas, contam com todas as mulheres (no DHS, as nunca casadas voltam pelo fator `awfactt`):

| Nascidas 1975-1985 | 2010 | 2015 | 2022 |
|---|---|---|---|
| Casou antes dos 18 (%) | 53,0 | 47,9 | 42,3 |
| Casou antes dos 15 (%) | 23,4 | 15,1 | 15,7 |
| Idade média ao casar | 17,2 | 18,2 | 19,1 |

| Casou antes dos 18 (%), por geração | 2010 | 2015 | 2022 |
|---|---|---|---|
| 1966-70 | 44,8 | 36,9 | — |
| 1971-75 | 52,1 | 44,7 | 37,1 |
| 1976-80 | 57,1 | 45,4 | 41,4 |
| 1981-85 | 49,2 | 50,2 | 42,2 |
| 1986-90 | — | 44,9 | 46,7 |

Essas mulheres já tinham casado (ou não) antes dos 18 quando a primeira pesquisa passou, então o número deveria ser o mesmo nos três anos. Ele **cai de 5 a 8 pontos a cada pesquisa** em quase todas as gerações. A queda tem o mesmo tamanho da mudança que queremos medir.

Causas possíveis, ainda não separadas:
- jeito de perguntar e de registrar (o DHS mede o início da coabitação, `v511`, e os MICS a idade ao casar);
- arredondamento da idade, que piora com o tempo desde o casamento;
- áreas cobertas diferentes em cada pesquisa (ver a Etapa 4).

Também em cada pesquisa as gerações mais velhas relatam menos casamento antes dos 18, o que sugere erro de memória ou de idade.

**Consequência:** a série bruta "casou antes dos 18" entre 25-49 (50,4 → 46,4 → 46,1) não pode ser lida como mudança real. É um caso claro de DIF. Os indicadores mais seguros são os das **mais jovens, medidos perto do casamento**: casou antes dos 18 entre 20-24 anos e % de casadas entre 15-17 anos, em cada pesquisa.

### 3.2 Diferença de idade: a idade do marido vem de fontes diferentes

| | 2010 (MICS4, `MA2`) | 2015 (DHS, `v730`) | 2022 (MICS6, `MA2`) |
|---|---|---|---|
| Não sabe a idade do marido (%) | 15,6 | 0,0 | 0,2 |
| Idade termina em 0 ou 5 (%) (sem arredondamento: ~20) | 60,1 | 40,1 | 35,3 |

No DHS, `v730` é igual à idade do marido na lista de moradores do domicílio (`hv105`, pela linha do marido `v034`) em 87% dos casos, com diferença média de 0,4 ano. Ou seja, a idade do marido vem, em grande parte, da lista de moradores, e não da resposta da mulher. Nos MICS é a mulher quem responde.

Em 2010, 16% não sabem e 60% das idades estão arredondadas. Se todas as que não sabem tivessem marido 10+ anos mais velho, o valor de 2010 iria a 41,5%; se nenhuma tivesse, a 25,2%. **O valor de 2010 (30,1%) é inconclusivo.** A comparação 2015 × 2022 (20,1 → 25,0) é mais limpa, mas ainda mistura fonte do domicílio com resposta da mulher.

### 3.3 Nora: a versão com cunhada

Ver a seção 2. A cunhada deve entrar se o item for usado como "mora com a família do marido".

## 4. Decisão e próximos passos

**Decisão: sem TRI para o casamento.** O eixo é apresentado item a item, cada um com sua ressalva:

| Item | Uso | Ressalva |
|---|---|---|
| Poligamia | série 2010 → 2015 → 2022 (8,5 → 7,8 → 10,3) | o mais limpo: mesma pergunta, quase sem "não sabe" |
| Casou antes dos 18 / 15 | **só nas mais jovens** (20-24 e 15-17), por pesquisa | a medida desliza entre pesquisas na mesma geração (DIF) |
| Marido 10+ anos mais velho | 2015 × 2022; 2010 só com os limites | fontes diferentes (lista de moradores × resposta da mulher) |
| Mora com a família do marido | contexto, por faixa de idade, com a cunhada | é fase da vida e estrutura do domicílio |
| Poligamia × diferença de idade | achado dentro de cada ano | razão de chances de 3 a 5, estável nos três anos |

Próximos passos do eixo:

1. **Indicadores das jovens** (trilha jovem do plano): casou antes dos 18 entre 20-24 anos e % de casadas entre 15-17, nos três anos, com `awfactt` no DHS.
2. **Calendário pós-2021 no MICS6:** casamentos depois de agosto de 2021 pela data do casamento, dentro da mesma pesquisa.
3. **Avisar o grupo:** o plano lista o casamento como "série dos 3 anos" na TRI. Ele passa a ser série item a item, e não entra no agrupamento de perfis por θ.
