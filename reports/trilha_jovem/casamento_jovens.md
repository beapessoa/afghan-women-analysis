# Casamento das jovens: 2010, 2015, 2022 e o primeiro ano depois de agosto de 2021

*Beatriz Pessôa · dezembro de 2026 · notebook: [notebooks/03_casamento_jovens.ipynb](../../notebooks/03_casamento_jovens.ipynb)*

A Etapa 2 ([casamento_diagnostico.md](../etapa2/casamento_diagnostico.md)) mostrou que a idade ao casar relatada pelas mulheres de 25-49 anos muda entre as pesquisas, mesmo dentro da mesma geração. Aqui usamos os indicadores medidos **perto do casamento**, que sofrem menos com isso. Todas as contas têm peso amostral e intervalo de 95% por bootstrap de conglomerados ([src/estimates.py](../../src/estimates.py)).

## Resumo

- **O casamento antes dos 18 caiu entre as jovens de 20-24 anos:** 40% em 2010, 35% em 2015 e 29% em 2022. Esses casamentos aconteceram **antes** de agosto de 2021: quem tinha 20-24 anos em 2022 fez 18 anos entre 2016 e 2020.
- **Meninas de 15-17 casadas:** 9,0% em 2010, 6,7% em 2015 e 7,6% em 2022. A diferença entre 2015 e 2022 está dentro da margem de erro.
- **No primeiro ano depois de agosto de 2021, o casamento de meninas de 15-17 não subiu.** A taxa de primeiro casamento das solteiras de 15-17 anos vinha caindo desde 2017 e ficou mais baixa ainda entre agosto de 2021 e agosto de 2022: 40 por mil por ano, contra 53 no ano anterior. Aos 18-19 anos, a taxa voltou ao nível de antes de 2020.

## 1. Indicadores das jovens nos três anos

% (intervalo de 95%). O denominador inclui todas as mulheres da idade. No DHS, as nunca casadas voltam pelo fator `awfactt`, e as casadas de 15-19 vêm da lista de moradores do domicílio.

| Indicador | 2010 (MICS4) | 2015 (DHS) | 2022 (MICS6) |
|---|---|---|---|
| Casou antes dos 18, mulheres de 20-24 | 40,3 (37,7-42,9) | 34,8 (33,4-36,3) | 28,7 (27,5-30,0) |
| Casou antes dos 15, mulheres de 20-24 | 14,7 (13,0-16,5) | 8,8 (7,7-9,8) | 9,6 (8,8-10,5) |
| Casada hoje, meninas de 15-17 | 9,0 (7,4-10,7) | 6,7 (5,7-7,7) | 7,6 (6,6-8,7) |
| Casada hoje, meninas de 15-19 | 19,8 (17,9-21,8) | 16,9 (15,8-18,0) | 16,4 (15,3-17,4) |

Conferência: no DHS, "casada hoje aos 15-17" dá 6,7% pela lista de moradores e 6,8% pelo arquivo das mulheres com `awfactt`. As duas formas de pôr as nunca casadas de volta batem.

**Cuidado com a leitura:** a Etapa 2 mostrou que a idade ao casar relatada desliza para mais tarde de uma pesquisa para a outra (cerca de 5 pontos na mesma geração). Entre as jovens o casamento é recente e o efeito deve ser menor, mas parte da queda de "antes dos 18" pode ser medida, e não mudança. "Casada hoje" não depende da idade ao casar e não tem esse problema.

## 2. Antes e depois de agosto de 2021, dentro do MICS6

Taxa de primeiro casamento das meninas solteiras, por mil por ano, em janelas de 12 meses que começam em agosto (Sunbula). A última janela termina em agosto de 2022, antes da primeira entrevista (outubro de 2022).

| Janela | 15-17 anos | 18-19 anos |
|---|---|---|
| ago/2017 - ago/2018 | 64,5 (56,8-72,6) | 132,8 (113,3-154,7) |
| ago/2018 - ago/2019 | 60,8 (52,5-69,6) | 114,4 (97,1-132,2) |
| ago/2019 - ago/2020 | 60,7 (53,1-68,6) | 123,1 (102,9-141,7) |
| ago/2020 - ago/2021 | 53,2 (44,4-61,7) | 98,0 (81,9-115,5) |
| **ago/2021 - ago/2022** | **40,1 (34,7-46,7)** | **123,6 (106,0-141,5)** |

Como ler: em cada ano entre agosto de 2021 e agosto de 2022, de cada mil meninas solteiras de 15-17 anos, cerca de 40 casaram. Entre 2017 e 2018 foram 65.

O que sustenta a comparação:
- **Mesma pesquisa, mesmas perguntas:** não há problema de questionários diferentes.
- **Ninguém ficou de fora pela idade:** as meninas que tinham 15-17 anos em qualquer janela tinham 15-22 na entrevista, e o MICS6 entrevista 15-49.
- **Resposta alta:** 99% das meninas de 15-17 da lista de moradores foram entrevistadas. Entre as casadas (esposa ou nora do chefe) foram 95-96%, o que é pouco para mudar a taxa.
- **Datas boas:** o mês do casamento foi imputado em menos de 1% dos casamentos de 2021-2022.
- **Estações:** cada janela tem um ano inteiro, e os casamentos se concentram na primavera e no verão.

Ressalvas:
- **É um ano só depois da tomada.** O MICS6 não diz nada sobre 2023 em diante.
- **Pode haver casamento escondido.** A idade mínima legal para meninas no Código Civil afegão era 16 anos. Se, depois de 2021, as famílias passaram a declarar menos casamentos de meninas (ou a declarar idades maiores), a taxa cai sem mudança real. Isso não se testa com estes dados.
- **Aos 18-19 anos não houve queda.** Uma parte dos casamentos pode ter passado dos 15-17 para os 18-19, ou a queda aos 15-17 pode ser de declaração.
- **A janela 2020-2021 é baixa nas duas idades,** talvez pela pandemia. Por isso comparamos com o período de 2017 a 2020, e não só com o ano anterior.

## 3. O que isso muda no eixo

Para a apresentação, o eixo casamento fica com três peças:

1. **Tendência de longo prazo** (2010 → 2015 → 2022): casou antes dos 18 entre 20-24 e casadas de 15-19, com a ressalva de medida.
2. **O primeiro ano depois de agosto de 2021**, pelo calendário do MICS6: o resultado mais direto sobre o período do Talibã que estes dados permitem.
3. **Poligamia e diferença de idade** (Etapa 2), como retrato do casamento das mulheres de 25-49.

**Conferido com os números oficiais** (DHS Program, UNICEF e UNFPA): os indicadores do quadro 1 batem com os publicados para 2015 e 2022, e ficam dentro de 0,4 ponto do citado para 2010. Detalhes em [../casamento/conferencia_oficial.csv](../casamento/conferencia_oficial.csv).
