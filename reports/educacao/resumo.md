# Análise Descritiva de Educação — Afeganistão (2010–2023)

Síntese dos achados das três pesquisas domiciliares harmonizadas (**MICS4 2010-11**, **AfDHS 2015** e **MICS6 2022-23**). Todas as estimativas são **ponderadas** (roster domiciliar: `hhweight` nos MICS, `hv005/1e6` com residentes *de jure* `hv102 == 1` no AfDHS 2015; arquivo de mulheres: `wmweight` nos MICS, `v005/1e6` no AfDHS 2015). Os intervalos de confiança de 95% (**IC 95%**) foram obtidos por **bootstrap de conglomerados dentro de estratos** (200 réplicas, semente fixa `20260414`; o estrato unitário `121` do MICS6 — Paktika urbano, 1 conglomerado — é sorteado deterministicamente em cada réplica). Nenhuma linha individual é exibida ou exportada.

---

## 1. Contexto e linha do tempo do campo e do veto

- **15/08/2021:** Tomada de Cabul pelo Talibã.
- **18/09/2021:** Reabertura das escolas secundárias (7ª–12ª série) apenas para meninos — proibição de fato para meninas, com exceções locais relatadas no fim de 2021 e em 2022 em seis províncias (**Balkh, Kunduz, Jawzjan, Sar-e-Pul, Faryab e Daykundi**).
- **23/03/2022:** Início do ano letivo afegão **1401** nas províncias frias; a reabertura prometida do secundário feminino foi revertida no próprio dia.
- **Calendários escolares:** províncias frias (~março–dezembro) vs. províncias quentes (Kandahar, Nangarhar, Helmand, Laghman, Kunarha, Nimroz e Farah; ~setembro–junho). Assim, o ano letivo **1400** (mar–dez/2021 nas frias) teve ~5 meses antes da tomada de Cabul (e interrupções por COVID-19), enquanto **1401** transcorreu integralmente sob o veto.
- **Datas de campo e conversão de calendário:**
  - **MICS4 2010-11:** out/2010–jul/2011 (`HH5Y`/`HH5M` gregorianos; pico em dez/2010–fev/2011). `ED5` = ano corrente (rótulo 2009–10), `ED7` = ano anterior (2008–09) — funciona como **placebo** com a mesma estrutura de pergunta e sem troca de regime.
  - **AfDHS 2015:** jun/2015–fev/2016 (`hv007 = 1394` e `hv006 = 1..11` no calendário Shamsi; meses 1–9 ≈ abr–dez/2015 e meses 10–11 ≈ jan–fev/2016, convertidos pela regra `ano_greg = hv007 + 621 + (hv006 >= 10)`). Não coletou frequência do ano anterior (`hv125`–`hv128` ausentes).
  - **MICS6 2022-23:** set/2022–fev/2023 (`HH5Y_G`/`HH5M_G` gregorianos; Shamsi `1401`, meses 7–12). `ED9` = ano 1401 (pós-veto) e `ED15` = ano 1400 (lembrança do ano anterior).

---

## 1b. O que as notícias ajudam a explicar

Notícias e relatórios servem de **contexto e hipótese**, não de medida.

- **Queda no primário, inclusive dos meninos (G3, G9).** A UNESCO conta 6,8 milhões de crianças no primário em 2019 e 5,7 milhões em 2022 ([ONU News](https://news.un.org/en/story/2024/08/1153191)). Escolas fechadas pela COVID por mais de 7 meses em 2020-2021 ([UNICEF](https://www.unicef.org/afghanistan/press-releases/reopening-schools-cannot-wait)); professores meses sem salário no fim de 2021 ([RFE/RL](https://www.globalsecurity.org/military/library/news/2021/11/mil-211124-gandhara01.htm)); turmas vazias e proibição de mulheres ensinarem meninos ([HRW](https://www.hrw.org/report/2023/12/06/schools-are-failing-boys-too/talibans-impact-boys-education-afghanistan)); domicílios chefiados por homens com criança trabalhando de 13% para 21% entre 2021 e 2022 ([RFE/RL](https://www.rferl.org/a/afghanistan-child-labor-humanitiarian-economic-crisis/32415971.html)).
- **Províncias de exceção (G4, G7).** Reabertura do secundário feminino em Kunduz, Balkh e Sar-e-Pul em out/2021 ([Dawn](https://www.dawn.com/news/1650274), [The National](https://www.thenationalnews.com/world/asia/2021/10/05/girls-return-to-some-secondary-schools-in-northern-afghanistan)); seis províncias segundo a [Amu TV](https://amu.tv/?p=30372); quase todas fechadas em 2023 ([EUAA](https://www.euaa.europa.eu/coi-report-afghanistan-country-focus/444-access-education)). O MICS6 pegou uma janela que já não existe.
- **Madrassas (G4).** Cerca de 95 mil meninas em madrassas em 2023 segundo o ministério ([The National](https://www.thenationalnews.com/world/2023/09/03/afghan-girls-enrol-in-madrassas-in-effort-to-keep-studying-after-secondary-school-ban)); mais de 7.000 madrassas registradas em 2024 ([VOA](https://www.globalsecurity.org/military/library/news/2024/03/mil-240314-voa05.htm)). No MICS6 o ensino islâmico formal ainda é 0,4% das meninas de 13 a 18 anos: a expansão veio depois do campo.
- **Casamento (ressalva do G6).** A ONU Mulheres estima por modelagem +25% de casamento infantil com o veto ([ONU Mulheres](https://knowledge.unwomen.org/sites/default/files/2024-06/Gender-country-profile-Afghanistan-Key-facts-and-figures-en.pdf)); o ODI relata casamentos em reação às restrições ([ODI](https://odi.org/documents/8902/Afghanistan_exec_summary.pdf)). Meninas que casam saem da casa dos pais e podem sumir do roster de origem: o efeito do veto seria **maior** do que o medido.
- **Bamyan e Cabul (G7).** Não há matrícula por província nas notícias. Há registro de ataques do Estado Islâmico-K a escolas hazaras ([GCPEA](https://protectingeducation.org/wp-content/uploads/eua_2024_afghanistan.pdf)); Bamyan é de maioria hazara. Hipótese, não conclusão.
- **Contagens nacionais.** 1,1 milhão (abr/2023), 1,4 milhão (ago/2024) e de 2,2 a 2,6 milhões (2025-2026) de meninas fora do secundário ([PBS](https://www.pbs.org/newshour/world/taliban-deliberately-deprived-1-4-million-afghan-girls-of-schooling-united-nations-agency-says), [UNICEF](https://www.unicef.org/press-releases/more-26-million-girls-afghanistan-have-been-denied-secondary-education-2021)): métodos e datas diferentes, não se comparam entre si.

---

## 2. Achados principais por gráfico (G1–G9)

### G1 e G2 — Coortes de nascimento (estoque, 20+ anos) e hiato de gênero
- **Expansão geracional real:** nas coortes nascidas entre 1950–54 e 1995–99 (medidas no MICS6), a proporção de mulheres com 20+ anos que já frequentaram escola (primário+) subiu de **1,1%** [0,3%; 2,3%] para **38,5%** [36,3%; 40,6%], e a de **6+ anos completos** subiu de **0,4%** [0,1%; 0,8%] para **28,6%** [26,5%; 30,5%]. Entre homens, "já frequentou" passou de **22,4%** [19,1%; 25,2%] para **63,7%** [61,8%; 65,7%].
- **Deriva de cobertura/relato entre pesquisas (achado central de G1):** em coortes adultas cuja escolaridade já estava encerrada há décadas, as três pesquisas deveriam coincidir. Contudo, o **AfDHS 2015 fica sistematicamente acima** tanto do MICS4 quanto do MICS6 nas mesmas coortes — por exemplo, entre homens nascidos em 1975–79: **36,1%** [33,1%; 39,0%] (MICS4), **43,8%** [41,8%; 46,7%] (AfDHS 2015) e **34,6%** [31,4%; 37,5%] (MICS6); entre mulheres de 1990–94: **29,9%** [27,3%; 33,1%] (AfDHS 2015) vs. **23,8%** [21,7%; 25,8%] (MICS6). Como a escolaridade dessas coortes já estava decidida, a diferença é de medida (que áreas cada pesquisa alcançou, relato), não mudança real; os dados não separam as duas causas. Consequência: diferenças pequenas de nível entre pesquisas não devem ser lidas como mudança.
- **Hiato de gênero (G2):** a diferença *Mulheres − Homens* em pontos percentuais aprofundou-se nas coortes nascidas entre 1950 e 1989 (porque a escola masculina cresceu antes da feminina, chegando a **−34,1 p.p.** [−36,6; −32,2] em 1985–89 no MICS6), mas começou a fechar nas coortes pós-1990 (**−25,2 p.p.** [−27,5; −23,2] em 1995–99, quando a razão F/M em "já frequentou" atingiu **0,61** [0,57; 0,63]).

### G3, G4 e G5 — Frequência escolar por idade (6–18), MICS6 1400×1401 e Placebo MICS4
- **Colapso no secundário feminino (G3 e G4):** nas meninas de **13–18 anos**, a frequência escolar atual passou de **30,8%** (2010) e **36,2%** (2015) para **14,3%** em 2022–23. Dentro do próprio MICS6 (mesmas meninas), a queda entre 1400 e 1401 é de **24,0% → 14,3%** (**−9,7 p.p.** [−11,1; −8,7]), concentrada a partir dos 13 anos (aos 15 anos: 23,8% → 13,4%; aos 16: 23,2% → 11,5%; aos 18: 14,1% → 6,3%).
- **Por que a frequência feminina em 13–18 não é zero em 1401 (G4)?** Dos **14,3%** de meninas de 13–18 anos frequentando escola em 1401 (`n = 15.147`):
  - **7,2%** [6,5%; 7,8%] (**50,3%** das que frequentam) estão no **primário (1ª–6ª série)** — entrada tardia/defasagem idade-série, não atingida pelo veto;
  - **4,0%** [3,6%; 4,5%] (**28,3%**) estão no **secundário inferior (7ª–9ª)** e **2,6%** [2,2%; 3,0%] (**18,0%**) no **secundário superior (10ª–12ª)** — sendo que **70,3%** das meninas no secundário inferior e **67,9%** no secundário superior residem nas **6 províncias de exceção**;
  - **0,4%** [0,3%; 0,5%] (**2,6%** das que frequentam) estão no **ensino islâmico formal** (`ED10A = 5`);
  - **0,1%** [0,1%; 0,2%] (**0,8%**) estão no **ensino superior** (universidades só foram fechadas para mulheres em dez/2022, durante o campo do MICS6).
- **Placebo MICS4 (G5):** no MICS4 (2008–09 → 2009–10), sem troca de regime, as curvas de 13–18 anos praticamente se sobrepõem (**−0,8 p.p.** em meninas; **−1,2 p.p.** em meninos), enquanto nas idades 6–12 ambos os sexos sobem (+3,9 p.p. em meninas; +4,4 p.p. em meninos) porque a criança estava um ano mais nova no ano anterior e ingressou na 1ª série.

### G6 — Diferença-em-diferenças (DiD) e Tripla Diferença (DDD) do veto
Estimativa conjunta equivalente a um modelo linear de probabilidade ponderado com interações completas `ano × grupo × pesquisa`, com IC 95% por bootstrap conjunto de conglomerados dentro de estratos (200 réplicas) e conferência por erro-padrão analítico robusto a conglomerados (`EP WLS`):

| Especificação (controle) | Pesquisa | Componente | n (não pond.) | Estimativa (p.p.) | IC 95% (bootstrap) | EP WLS (cluster) |
|---|---|---|---:|---:|---|---:|
| Meninos 13–18 | MICS6 2022-23 | Δ Meninas 13–18 (1401 − 1400) | 15.147 | **−9,69** | [−11,12; −8,69] | — |
| Meninos 13–18 | MICS6 2022-23 | Δ Meninos 13–18 (1401 − 1400) | 14.543 | **−3,71** | [−4,54; −2,83] | — |
| Meninos 13–18 | MICS6 2022-23 | **DiD MICS6 (Tratadas − Controle)** | 29.690 | **−5,98** | [−7,24; −4,85] | 0,94 |
| Meninos 13–18 | MICS4 2010-11 | Δ Meninas 13–18 (Placebo) | 7.937 | **−0,76** | [−1,03; −0,52] | — |
| Meninos 13–18 | MICS4 2010-11 | Δ Meninos 13–18 (Placebo) | 8.310 | **−1,20** | [−1,59; −0,84] | — |
| Meninos 13–18 | MICS4 2010-11 | **DiD MICS4 Placebo** | 16.247 | **+0,43** | [−0,00; +0,82] | 0,24 |
| Meninos 13–18 | **MICS6 − MICS4** | **DDD: Efeito líquido do veto** | 45.937 | **−6,42** | **[−7,74; −5,08]** | 0,97 |
| Meninas 7–12 | MICS6 2022-23 | Δ Meninas 13–18 (1401 − 1400) | 15.147 | **−9,69** | [−11,12; −8,69] | — |
| Meninas 7–12 | MICS6 2022-23 | Δ Meninas 7–12 (1401 − 1400) | 18.303 | **+7,55** | [+6,59; +8,54] | — |
| Meninas 7–12 | MICS6 2022-23 | **DiD MICS6 (Tratadas − Controle)** | 33.450 | **−17,24** | [−18,71; −15,95] | 0,97 |
| Meninas 7–12 | MICS4 2010-11 | Δ Meninas 13–18 (Placebo) | 7.937 | **−0,76** | [−1,03; −0,52] | — |
| Meninas 7–12 | MICS4 2010-11 | Δ Meninas 7–12 (Placebo) | 8.922 | **+3,93** | [+3,30; +4,50] | — |
| Meninas 7–12 | MICS4 2010-11 | **DiD MICS4 Placebo** | 16.859 | **−4,69** | [−5,42; −4,12] | 0,38 |
| Meninas 7–12 | **MICS6 − MICS4** | **DDD: Efeito líquido do veto** | 50.309 | **−12,55** | **[−14,14; −11,14]** | 1,04 |

**Leitura:** ambos os controles confirmam um impacto líquido robusto e negativo do veto. O controle de **meninos 13–18** produz um DDD mais conservador (**−6,4 p.p.** [−7,7; −5,1]) porque a frequência dos próprios meninos adolescentes também caiu (−3,7 p.p.) sob a crise econômica de 1401 e porque parte das meninas 13–18 já estava fora da escola em 1400 (base de apenas 24,0% — ou seja, −6,4 p.p. equivale a mais de um quarto da base pré-veto, e a queda bruta de −9,7 p.p. a 40% da base). O controle de **meninas 7–12** produz DDD de **−12,6 p.p.** [−14,1; −11,1], descontando o efeito natural de ingresso no primário medido pelo placebo MICS4 (−4,7 p.p.). Note que o efeito total do veto pode ser ainda maior do que o captado entre 1400 e 1401, porque o ano 1400 já teve ~4 meses após a tomada de Cabul (set–dez/2021) em províncias frias e fechamentos por COVID-19.

### G7 — Heterogeneidade provincial no MICS6 (meninas 13–18, 1400 → 1401)
Todas as 34 províncias têm `n ≥ 319` meninas de 13–18 anos no MICS6 (nenhuma célula `n < 25`).
- **Maiores colapsos (províncias com alta escolarização pré-veto e sem exceção):** **Bamyan** (−42,0 p.p. [−53,2; −30,6]: 52,8% → 10,8%), **Kabul** (−32,0 p.p. [−38,6; −27,4]: 40,3% → 8,4%), **Parwan** (−25,7 p.p. [−34,8; −18,9]: 34,7% → 9,0%), **Takhar** (−15,7 p.p. [−21,0; −11,1]), **Laghman** (−14,0 p.p. [−19,0; −9,5]) e **Herat** (−13,2 p.p. [−19,0; −8,2]).
- **As 6 províncias de exceção relatadas** ocupam **exatamente as 6 maiores taxas de frequência em 1401** entre todas as 34 províncias: **Balkh** (51,6% [40,5%; 64,1%]; −7,8 p.p.), **Daykundi** (44,1% [34,6%; 56,2%]; −4,9 p.p.), **Sar-e-Pul** (31,4% [19,2%; 44,0%]; −8,9 p.p.), **Kunduz** (31,1% [24,7%; 36,9%]; −4,5 p.p.), **Jawzjan** (26,4% [19,0%; 32,9%]; −0,9 p.p.) e **Faryab** (20,6% [13,8%; 28,4%]; +0,8 p.p.).
- **Efeito piso:** províncias com queda próxima de zero fora da lista de exceções (como Paktika 1,0% → 1,2%, Kandahar 3,8% → 2,9%, Zabul 4,1% → 2,9%, Urozgan 4,3% → 3,9%) já partiam de níveis mínimos antes do veto.

### G8 — Mulheres entrevistadas, já casadas 25–49 anos
Reutilizando `mulheres.parquet` e `respostas.parquet` (estoque acumulado em gerações adultas, ainda pouco afetado pelo veto de 2022):
- **Nunca frequentou (`0_nunca`):** caiu de **91,8%** [90,9%; 92,8%] (2010) e **88,0%** [86,8%; 89,3%] (2015) para **82,6%** [81,5%; 83,9%] (2022). No **urbano**: 72,1% → 73,7% → **67,6%** [63,9%; 71,0%]; no **rural**: 96,1% → 92,4% → **88,1%** [87,1%; 89,1%].
- **12+ anos completos (`4_12mais`):** subiu de **2,3%** [1,9%; 2,8%] (2010) e **3,4%** [2,8%; 4,1%] (2015) para **5,8%** [5,1%; 6,6%] (2022) — chegando a **13,3%** [11,1%; 16,1%] no urbano e **3,1%** [2,6%; 3,7%] no rural.
- **Alfabetização:** subiu de **5,8%** [5,1%; 6,6%] (2010) e **7,2%** [6,2%; 8,1%] (2015) para **13,9%** [12,8%; 14,9%] (2022), com salto tanto no urbano (20,9% → 18,9% → **26,9%** [23,7%; 30,7%]) quanto no rural (2,5% → 3,5% → **9,1%** [8,2%; 10,1%]). Ressalva da Etapa 1: no MICS6, 1,7% das sem escolaridade leem a frase inteira contra 0,4% em MICS4/AfDHS (~1 p.p. de diferença de medida).
- **Quanto o recorte "só já casadas" pesa (G8b, seção 12.1).** Comparamos todas as mulheres com as já casadas da mesma idade: nos MICS pelo questionário de mulheres (`MSTATUS`) e no DHS 2015 pelo roster (`hv116`, estado civil de todos os moradores de 15+). Aos 25-49 anos, as já casadas são 96% (2010 e 2015) e 93% (2022), e o recorte soma só **+0,9 / +1,0 / +2,2 pontos** a "nunca foi à escola" e tira **0,7 (2010) e 2,0 (2022) pontos** da alfabetização. O viés cresce em 2022: a alfabetização de todas vai de 6,5% a 15,9% (+9,4), contra +8,1 nas casadas. Aos 15-24 o recorte distorce muito (11 a 15 pontos). A alfabetização de 2015 de todas as mulheres não pode ser checada (não existe no roster).

---

## 3. G9 — Investigação da queda no primário (7–12 anos: 52,6% → 39,2%)

Por que a frequência escolar de meninas de 7–12 anos caiu **−13,4 p.p.** entre AfDHS 2015 (**52,6%** [49,9%; 55,5%]) e MICS6 2022-23 (**39,2%** [37,5%; 41,4%]), se o veto formal incidiu apenas sobre o secundário? Os dados testam seis hipóteses:

| Hipótese | Veredito | Evidência nos dados |
|---|---|---|
| **H1. Sobrestimação / viés de cobertura do AfDHS 2015 em áreas inseguras** | **Apoiada (fator principal do pico de 2015)** | O mesmo padrão aparece nas **coortes adultas 20+ em G1** (escolaridade já fixa), onde o AfDHS 2015 supera MICS4 e MICS6 em +5 a +12 p.p. entre homens e +2 a +6 p.p. entre mulheres. No primário, províncias com forte insegurança rural em 2015 exibem saltos implausíveis em 2015 e retorno em 2022 (Zabul: 19,0% → 69,8% → 6,8%; Badghis: 37,7% → 71,6% → 16,6%; Ghor: 29,4% → 71,4% → 17,5%). |
| **H2. Disrupção real pós-2020/2021 atingindo ambos os sexos (crise econômica, pobreza, trabalho infantil, COVID-19, entrada tardia)** | **Apoiada (fator real relevante)** | A queda 2015→2022 atinge **meninos ainda mais do que meninas** (**−20,5 p.p.**: 72,1% [69,1%; 74,7%] → 51,6% [50,2%; 53,8%]) e ocorre em **todas as idades de 7 a 12 anos** e em áreas **urbanas e rurais** (meninas urbanas: 67,6% → 76,8% → 59,0%; meninos urbanos: 76,1% → 84,4% → 68,8%). Além disso, o MICS6 cai **abaixo do próprio MICS4 2010-11** (meninas 44,1% → 39,2%; meninos 59,1% → 51,6%) e abre uma folga inédita entre "já frequentou" e "frequenta atual" de **6,6 p.p.** nas meninas (45,8% vs. 39,2%) e **6,4 p.p.** nos meninos (58,0% vs. 51,6%), contra <1 p.p. em 2010 e 2,3–2,9 p.p. em 2015. |
| **H3. Veto ou restrição direcionada especificamente a meninas no primário** | **Descartada como explicação principal** | Meninos de 7–12 caíram mais do que meninas (−20,5 vs. −13,4 p.p.), reduzindo a vantagem masculina nessa faixa de 19,5 p.p. (2015) para 12,5 p.p. (2022). Apenas aos **12 anos** (fronteira com o secundário/puberdade) há sinal de queda adicional relativa em meninas (52,9% → 34,7%, −18,3 p.p., embora meninos de 12 também caiam −25,7 p.p.). |
| **H4. Peso ou mudança de definição do ensino islâmico formal no MICS6** | **Descartada** | O ensino islâmico formal (`ED10A = 5`) representa apenas **0,38%** [0,26%; 0,50%] das meninas de 7–12 e **1,14%** [0,91%; 1,38%] dos meninos de 7–12. Excluí-lo reduziria a taxa feminina apenas de 39,2% para **38,8%**. |
| **H5. Mudança na composição de províncias ou ausência de províncias entre pesquisas** | **Descartada (composição entre províncias)** | Todas as **34 províncias** estão presentes nas três pesquisas; a queda ocorre em **26 de 34 províncias**. Reponderar o MICS6 pela distribuição província × urbano/rural do AfDHS 2015 eleva meninas 7–12 em apenas +1,5 p.p. (de 39,2% para **41,1%**) e meninos em +0,2 p.p. (51,6% → **51,9%**). A diferença de cobertura é *intraprovincial* (H1), não falta de províncias. |
| **H6. Sazonalidade do mês de entrevista / definição de idade (`HL6` vs. `schage`)** | **Parcial / secundária (não explica o grosso da queda)** | O AfDHS 2015 concentrou entrevistas em jun–dez/2015 (durante o ano letivo nas províncias frias), enquanto MICS4 (dez–fev) e MICS6 (set–fev, com 44% em jan–fev/2023) concentraram mais entrevistas no inverno — mas MICS4 também foi no inverno e teve taxas maiores que MICS6. Além disso, trocar idade na entrevista (`HL6`) por `schage` no MICS6 quase não altera meninas 7–12 (**39,2% → 39,3%**). |

**Síntese do G9:** a queda aparente de 52,6% → 39,2% no primário feminino é a **soma de dois fenômenos**: (1) um **AfDHS 2015 alto demais**, compatível com diferenças de cobertura ou de relato (indicado pelas coortes adultas em G1 e pelos saltos extremos em Zabul, Badghis e Ghor), e (2) uma **deterioração real e generalizada pós-2020/2021** que atingiu **meninos e meninas** no primário (urbano e rural), elevando a evasão/não-frequência entre quem já havia ingressado na escola (folga de ~6,5 p.p. entre "já frequentou" e "frequenta").

---

## 4. Ressalvas metodológicas gerais

1. **Meninas casadas e composição do roster:** no roster domiciliar, adolescentes que se casam migram para o domicílio do marido (não "somem" da amostra nacional, mas deixam o domicílio dos pais e passam a ser reportadas por outro informante — frequentemente sogro/cunhado — o que pode introduzir sub-relato escolar). Já no arquivo de mulheres (`mulheres.parquet`), o AfDHS 2015 entrevistou **somente mulheres já casadas**, razão pela qual G8 restringe as três pesquisas a `casadas 25–49`.
2. **Memória do ano 1400 e COVID-19:** `ED15` (MICS6) e `ED7` (MICS4) são medidas retrospectivas respondidas pelo informante do domicílio. No MICS6, 1400 também sofreu fechamentos parciais por COVID-19 e ~4 meses pós-tomada de Cabul; logo, a queda 1400→1401 é um **limite inferior** do impacto total em relação ao período pré-pandemia/pré-Talibã.
3. **Idade na entrevista vs. `schage`:** todas as comparações entre 3 pesquisas usam idade na entrevista (`HL6` / `hv105`) porque o AfDHS 2015 não traz `schage`. A diferença no MICS6 é mínima para meninas 7–12 (0,1 p.p.), mas um pouco maior em meninos (+2,1 p.p.) e no MICS4 (+2,4 p.p. F / +4,0 p.p. M).
4. **Ensino islâmico formal:** no MICS6, `ED4`/`ED9`/`ED15` incluem madraças formais (`ED10A = 5`), que pesam pouco no agregado (0,4% das meninas 7–12 e 13–18; 1,1%–1,6% dos meninos), mas podem ter crescido após o fechamento do campo em fev/2023.
5. **Calendário Shamsi no AfDHS 2015:** `hv006` (mês Shamsi 1..11) e `hv007` (`1394`) foram convertidos para ano/mês gregoriano aproximado (`ano_greg = 1394 + 621 + (hv006 >= 10)`), com imprecisão residual de ±10 dias nas fronteiras de mês que não afeta faixas de coorte de 5 anos.

---

## 5. Parte 4 — Aprendizado de máquina e mudança de regime (G10–G16)

Aplicamos uma **Regressão Logística** ponderada (universo de **7 a 18 anos**, residentes *de jure*; `104.231` crianças antes de 2021 e `67.231` no MICS6 2022-23, com divisão treino/teste por conglomerado e covariáveis domiciliares — área, província, quintil de riqueza, escolaridade e sexo do chefe, presença de mulher adulta 20+ escolarizada e status de esposa/nora do chefe):

- **Validação antes de 2021 (G11):** no teste por conglomerado (`MICS4 + AfDHS 2015`), a **Regressão Logística** atinge **ROC-AUC = `0,793`**, **F1 = `0,755`**, **recall da classe "não frequenta" = `0,676`** e **escore de Brier = `0,184`**, com curva de calibração próxima da diagonal (média prevista de 54,1% contra 55,9% observada).
- **Experimento de mudança de regime (G13–G14):** treinada em `MICS4 + AfDHS 2015` e aplicada ao MICS6 2022 (ano 1401), a logística prevê **35,0%** de frequência para **meninas de 13–18 anos** contra **14,3%** observado (**−20,7 p.p.** [−22,1; −19,5], perda de 59% do esperado), e **64,4%** contra **45,4%** para **meninos de 13–18 anos** (**−19,0 p.p.** [−20,5; −17,4], perda de 30%). Entre meninas de 13–18, os maiores desvios ocorrem nas áreas **urbanas** (**−34,3 p.p.** vs. **−16,0 p.p.** rural) e no **quintil mais rico Q5** (**−36,9 p.p.** vs. **−11,3 p.p.** em Q1).
- **Robustez (G15):** a diferença líquida `desvio meninas 13–18 − desvio meninos 13–18` é de **−1,7 p.p.** [−3,4; −0,2] no treino combinado (porque o AfDHS 2015 infla mais os meninos, como mostra o **placebo MICS4 → AfDHS 2015** de **−3,7 p.p.** [−6,6; −0,3]), mas passa a **−4,4 p.p.** [−6,1; −3,0] treinando só no MICS4 e a **−7,4 p.p.** [−9,2; −5,9] na variante mais limpa (**MICS6 1400 com idade − 1 → MICS6 1401**), confirmando a DDD de **−6,4 p.p.** da Parte 3.
- **O que mudou nas regras (G16, razões de chances com bootstrap de conglomerado `B = 100`, sem polinômio de idade colinear):** as três mudanças principais mais fortes foram **`menina × 13–18`** (**0,65** [0,59; 0,72] → **0,29** [0,26; 0,32], −54,9%), **`urbano`** (**1,99** [1,78; 2,33] → **1,15** [1,01; 1,31], −42,2%) e **`menina` base 7–12** (**0,39** → **0,53**, +37,2%, reflexo da queda ainda maior dos meninos no primário). **`Idade 13–18` (meninos vs. 7–12)** fica estável abaixo de 1 (**0,72 → 0,67**). Entre os fatores domiciliares, **mulher adulta (20+) escolarizada na casa** é o maior fator protetor (**2,04 → 1,68**), **esposa/nora do chefe** é a maior barreira (**0,09 → 0,18**) e **domicílio chefiado por mulher** mantém associação positiva (**1,49 → 1,41**).

