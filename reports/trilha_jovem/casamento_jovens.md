# Casamento das jovens: 2010, 2015, 2022 e o primeiro ano depois de agosto de 2021

*Beatriz Pessôa · dezembro de 2026 · notebook: [notebooks/03_casamento_jovens.ipynb](../../notebooks/03_casamento_jovens.ipynb)*

A Etapa 2 ([casamento_diagnostico.md](../etapa2/casamento_diagnostico.md)) mostrou que a idade ao casar relatada pelas mulheres de 25-49 anos muda entre as pesquisas, mesmo dentro da mesma geração. Aqui usamos os indicadores medidos **perto do casamento**, que sofrem menos com isso. Todas as contas têm peso amostral e intervalo de 95% por bootstrap de conglomerados ([src/estimates.py](../../src/estimates.py)).

## Resumo

- **O casamento antes dos 18 caiu entre as jovens de 20-24 anos:** 40% em 2010, 35% em 2015 e 29% em 2022. Esses casamentos aconteceram **antes** de agosto de 2021: quem tinha 20-24 anos em 2022 fez 18 anos entre 2016 e 2020.
- **Meninas de 15-17 casadas:** 9,0% em 2010, 6,7% em 2015 e 7,6% em 2022. A diferença entre 2015 e 2022 está dentro da margem de erro.
- **No primeiro ano depois de agosto de 2021, o casamento de meninas de 15-17 não subiu.** A taxa de primeiro casamento das solteiras de 15-17 anos vinha caindo desde 2017 e ficou mais baixa ainda entre agosto de 2021 e agosto de 2022: 40 por mil por ano, contra 53 no ano anterior. Aos 18-19 anos, a taxa voltou ao nível de antes de 2020.
- **A queda do casamento antes dos 18 veio das ricas e das urbanas.** Em 2022, 44% das mulheres de 20-24 mais pobres casaram antes dos 18, contra 18% das mais ricas.
- **Quem está casada em 2022:** as meninas mais pobres, rurais e sem escolaridade (21% das sem escolaridade aos 15-19, contra 9% das que têm secundário). É associação, não causa.

## 1. Indicadores das jovens nos três anos

% (intervalo de 95%). O denominador inclui todas as mulheres da idade. No DHS, as nunca casadas voltam pelo fator `awfactt`, e as casadas de 15-19 vêm da lista de moradores do domicílio.

| Indicador | 2010 (MICS4) | 2015 (DHS) | 2022 (MICS6) |
|---|---|---|---|
| Casou antes dos 18, mulheres de 20-24 | 40,3 (37,7-42,9) | 34,8 (33,4-36,3) | 28,7 (27,5-30,0) |
| Casou antes dos 15, mulheres de 20-24 | 14,7 (13,0-16,5) | 8,8 (7,7-9,8) | 9,6 (8,8-10,5) |
| Casada hoje, meninas de 15-17 | 9,0 (7,4-10,7) | 6,7 (5,7-7,7) | 7,6 (6,6-8,7) |
| Casada hoje, meninas de 15-19 | 19,8 (17,9-21,8) | 16,9 (15,8-18,0) | 16,4 (15,3-17,4) |

![Casamento das jovens nos três anos](figuras/jovens_tres_anos.png)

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

![Taxa de primeiro casamento no MICS6](figuras/calendario_mics6.png)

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

## 3. Desigualdade: casou antes dos 18 por área e riqueza (mulheres de 20-24)

% (intervalo de 95%). No DHS, as nunca casadas voltam pelo fator de cada recorte (`awfactu` e `awfactw`).

| Grupo | 2010 | 2015 | 2022 |
|---|---|---|---|
| Urbana | 30,0 (26,9-33,1) | 30,9 (27,8-34,2) | 20,2 (17,8-23,0) |
| Rural | 42,8 (39,5-45,7) | 36,4 (34,8-37,9) | 31,9 (30,3-33,3) |
| Q1 (mais pobres) | 55,2 (48,6-61,7) | 40,7 (37,7-43,9) | 43,6 (40,9-46,7) |
| Q3 | 42,4 (37,6-46,8) | 32,8 (29,2-36,2) | 28,8 (26,6-31,3) |
| Q5 (mais ricas) | 30,9 (27,8-34,4) | 28,9 (25,9-32,4) | 17,5 (15,2-19,8) |
| **Diferença rural − urbana** | 12,8 | 5,5 | 11,7 |
| **Diferença Q1 − Q5** | 24,3 | 11,8 | 26,1 |

![Casou antes dos 18 por área e riqueza](figuras/desigualdade_antes18.png)

- **Dentro de cada ano,** as mais pobres e as rurais casam mais cedo. É a comparação mais confiável, porque todos os grupos responderam ao mesmo questionário.
- **De 2015 para 2022,** a queda veio das mais ricas e das urbanas (cerca de −11 pontos cada). Entre as mais pobres não caiu (40,7 → 43,6, intervalos que se cruzam).
- São casamentos anteriores a agosto de 2021.
- **2015 parece fora da curva** (distâncias menores). Pode ser a amostra do DHS, que deixou de fora áreas inseguras. Por isso a leitura principal é dentro de cada ano.

## 4. Quem está casada em 2022? (pergunta da Maria Clara)

% casadas hoje no MICS6 (intervalo de 95%):

| Grupo | 15-19 | 20-24 |
|---|---|---|
| Todas | 16,4 (15,3-17,4) | 56,9 (55,2-58,4) |
| Urbana | 13,1 (11,1-14,9) | 48,9 (45,8-52,8) |
| Rural | 17,6 (16,2-19,0) | 59,8 (58,2-61,5) |
| Q1 (mais pobres) | 21,1 (18,3-23,7) | 67,2 (64,2-70,0) |
| Q5 (mais ricas) | 13,7 (11,6-15,6) | 49,4 (46,0-52,6) |
| Sem escolaridade | 21,1 (19,6-22,6) | 63,8 (61,9-65,8) |
| Primário | 15,2 (12,2-17,7) | 57,8 (54,3-61,6) |
| Secundário ou mais | 9,4 (8,0-10,5) | 43,1 (40,4-45,5) |

![Casadas por grupo em 2022](figuras/casadas_por_grupo_2022.png)

- O estado civil se concentra entre as mais pobres, as rurais e as sem escolaridade. A maior diferença é a da escolaridade.
- **Associação, não causa:** a escolaridade pode ser consequência do casamento (a menina casada sai da escola), e riqueza e área andam juntas.
- **Sobre "quem é mais livre":** esta tabela não responde. Ela mostra que comparar casadas com solteiras é, em boa parte, comparar mulheres mais pobres e menos escolarizadas com mais ricas e escolarizadas.

## 5. O que isso muda no eixo

Para a apresentação, o eixo casamento fica com quatro peças:

1. **Tendência de longo prazo** (2010 → 2015 → 2022): casou antes dos 18 entre 20-24 e casadas de 15-19, com a ressalva de medida.
2. **O primeiro ano depois de agosto de 2021**, pelo calendário do MICS6: o resultado mais direto sobre o período do Talibã que estes dados permitem.
3. **Desigualdade** dentro de cada ano, por área e riqueza.
4. **Poligamia e diferença de idade** (Etapa 2), como retrato do casamento das mulheres de 25-49.

A regressão do calendário, as curvas por geração e a relação entre escola e casamento estão em [casamento_modelos.md](casamento_modelos.md). O que só o DHS 2015 mediu (decisões, controle, violência, normas) está em [../dhs2015/dhs2015_exploracao.md](../dhs2015/dhs2015_exploracao.md).
