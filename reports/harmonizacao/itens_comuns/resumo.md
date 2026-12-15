# Itens-âncora para IRT: MICS4 2010-11, AfDHS 2015, MICS6 2022-23

Arquivo detalhado: `itens_candidatos.csv` (71 itens). Prevalências em %, ponderadas (DHS `v005/1e6`, MICS `wmweight`; roster: DHS `hv005/1e6` de jure, MICS `hhweight`; violência: DHS `d005/1e6`). População: mulheres já casadas de 25 a 49 anos, dentro do universo de cada item (parto: último nascido vivo nos últimos 2 anos). Itens do roster: mulheres e meninas por faixa de idade. A lista de variáveis veio do arquivo completo (`scan.json`), não das listas reduzidas do crosswalk.

## 1. Âncoras por construto

"3" = liga as três pesquisas. "2" = liga só duas (par entre parênteses). A barra do grupo é de 3 âncoras por par de pesquisas comparado.

| Construto | âncoras nas 3 | âncoras em 2 | Passa a barra de 3? |
|---|---|---|---|
| 1. Qualidade do parto | 12 | 4 (3 em 2015x2022, 1 em 2010x2015) | sim, nos três pares |
| 2. Acesso à saúde | 0 | 1 (2015x2022) | **não** |
| 3. Mídia e informação | 0 | 3 (2015x2022) | sim, só 2015x2022; jornal é raro demais (2%, 1%) |
| 4. Educação | 16 linhas (6 no arquivo de mulheres, 10 no roster) | 0 | sim pela contagem, mas os itens são limiares aninhados de uma variável (ver abaixo) |
| 5. Casamento e controle conjugal | 5 | 0 | sim, nos três pares |
| 6. Autonomia nas decisões | 0 | 0 | **não** (só DHS) |
| 7. Recursos próprios | 0 | 0 | **não** (trabalho e bens só no DHS; celular só no MICS6) |
| 8. Normas e violência | 0 | 5 (2010x2015) | sim, só 2010x2015; nada liga a 2022 |
| 9. Saúde reprodutiva | 1 | 3 (2010x2015) | sim em 2010x2015; **não** em 2015x2022 nem 2010x2022 (só 1 item) |

Itens aninhados contam como um item só no IRT (local dependence): frequentou > 6 > 9 > 12 anos; casou antes de 15 dentro de antes de 18; vacina 2+ doses dentro de alguma dose; método moderno dentro de qualquer método. Junte cada grupo num item ordinal. Depois disso, Educação fica com 2 itens independentes no arquivo de mulheres (escolaridade ordinal e alfabetização, que já vale 1 para quem tem secundário) e 2 no roster (escolaridade ordinal e frequência atual). Para Educação, um escore IRT acrescenta pouco sobre a própria escolaridade. Casamento fica com 4 itens independentes.

## 2. Ordem de dificuldade (mais comum para mais raro)

Calculada em `compute.py`, por par de pesquisas, com Spearman entre as ordens.

- **Mídia, Educação (mulheres e roster), Normas e violência, Saúde reprodutiva:** ordem idêntica em todos os pares (Spearman 1,00).
- **Casamento:** Spearman 0,90; só "casou antes de 15" e "nora do chefe" trocam de lugar em 2015 (14,3% contra 15,9%).
- **Qualidade do parto, todos os itens:** Spearman 0,81 (2010x2015), 0,58 (2010x2022), 0,85 (2015x2022). Quem quebra a ordem: amamentação na 1ª hora, sem pré-lácteo e as duas vacinas, que ficam estáveis ou oscilam enquanto o cuidado sobe 20 p.p. ou mais.
- **Qualidade do parto, núcleo de cuidado** (pré-natal, 4 consultas, pressão, urina, sangue, parto com profissional, parto em estabelecimento): Spearman 0,90 / 0,95 / 0,90. As inversões são entre itens a poucos pontos de distância. Recomendação: âncoras do construto 1 = esse núcleo; vacina e amamentação entram como específicos ou vão para um teste de DIF.

## 3. Itens suspeitos

- **Cesárea (descartada).** Os MICS só perguntam a partos em estabelecimento (MN19, MN21). O 13,1% / 4,0% / 8,5% anterior misturava universos. Com um universo só, dá 4,2 / 4,0 / 5,6. Só entre partos em estabelecimento, dá 13,0 / 7,6 / 8,5.
- **pos_parto_mae** cai de 44,6% para 37,0%, mas o parto em estabelecimento sobe de 52,5% para 65,5%. Entre partos em estabelecimento, DHS `m62_1` = 66,4% e MICS6 `PN5` = 47,7%. **pos_parto_bebe** sobe de 25,0% para 35,5% (DHS `m70_1` = 30,4% contra MICS6 `PN4|PN6` = 47,8%). Mãe e bebê andam em direções opostas, sinal de pergunta ou fluxo diferente.
- **casou_antes_15 e casou_antes_18.** Na mesma coorte (nascidas em 1975-85), o valor deveria ser constante. Antes de 15: 23,3 / 15,4 / 15,9. Antes de 18: 54,3 / 48,7 / 43,0. Idade média: 17,3 / 18,2 / 19,1. É deriva de medida, não mudança. O DHS mede início da coabitação (`v511`).
- **dif_idade_10**: 30,1 / 20,1 / 25,0. O DHS sai da tendência e `v730` não tem nenhum "não sabe".
- **r_frequenta_atual_7_12**: o primário cai de 52,6% (2015) para 39,2% (2022), mas o veto foi ao secundário. Confira com o relatório do MICS6. Já a queda em 13-18 (36,2% para 14,3%) é real. Dentro do MICS6, as mesmas meninas caem de 24,0% (1400) para 14,3% (1401).
- **radio_semanal**: 23,2% para 8,6%. Pode ser real, mas é grande.
- **amamentacao_1h** (56,1 / 41,4 / 47,6) e **sem_prelacteo** (68,0 / 55,5 / 65,4) não são monotônicos e seu encaixe no construto 1 é fraco.
- **alfabetizada**: no MICS6, 1,7% das mulheres sem escolaridade leem a frase inteira, contra 0,4% nas outras duas pesquisas. O efeito é de cerca de 1 p.p.
- **DHS roster**: `hv106` conta só o nível concluído. Há 1.320 meninas de 7-12 anos na 1ª série com `hv106` = 0. Use `hv121` para frequência. Para 15+ anos, o efeito é desprezível (4 casos).

## 4. Códigos a conferir no questionário ou dicionário

1. MICS4 `MN28` ("Receiving vitamine A"): é a mãe? Em qual janela após o parto?
2. DHS `m66_1` e `m70_1` contra MICS6 `PN*`: janela ("2 meses") e se a checagem antes da alta entra.
3. DHS `m19_1` = 9998 e `m19a_1` = 9 ("special answers"): o bebê foi pesado?
4. DHS `v730`: vem da resposta da mulher ou do roster?
5. MICS4 `DV1F`: o rótulo está cortado ("if she isn't wearing...").
6. MICS4 `ED5`: o rótulo diz ano letivo 2009-2010, mas o campo foi em 2010-11.
7. Frequência escolar: os relatórios oficiais usam `schage` (idade no início do ano letivo); aqui usei a idade na entrevista.
8. MICS4 `WAGEM`: como foi derivado (`MA8` e `MA9`, imputação)? Pode explicar o "antes de 15" alto.
9. DHS `m34_1` = 101 ("1 hora") ficou fora de "1ª hora"; no MICS, só horas = 0 entra.
10. MICS4 `CP3K` (LAM) entrou como moderno, igual ao `v313` do DHS. Confira a classificação do MICS4.
11. MICS6 `welevel`: o ensino islâmico formal (`WB6A` = 5) é distribuído entre os níveis pela série.
12. Datas CMC têm base diferente: MICS4 gregoriana (1900), DHS Shamsi (1300), MICS6 Shamsi (1200). Diferenças dentro de uma pesquisa estão certas. Coorte ou data entre pesquisas precisa de conversão.

## 5. O que o documento do grupo e o crosswalk erraram

- **Cesárea no núcleo de 6.1:** não é âncora. A direção está errada e o universo do MICS é outro.
- **Itens "a confirmar" que existem:** nº de consultas (`m14_1`, `MN3`, `MN5`), vacina antitetânica no MICS6 (`MN8`, `MN9`), pós-parto no MICS6 (`PN*`), anos de estudo nos MICS (nível + série), escola em 1400 e 1401 (`WB9`/`WB11` só até 24 anos; `ED9`/`ED15` no roster) e "mora com os sogros" (`HL3` = 4 do roster, ligado por `LN`).
- **Itens "a confirmar" que não existem:** pós-parto no MICS4 e trabalho da mulher nos dois MICS. Recursos próprios não tem série.
- **Mídia, 6.3:** `s714d` não é uso de internet; é "viu PF na internet". O DHS só tem celular do domicílio (`hv243a`), não o da mulher.
- **Acesso, 6.2:** o MICS6 não tem nenhum item de barreira ("pouco" é na verdade zero). Só o mês da 1ª consulta liga 2015 a 2022.
- **Faixas "m2a_1…m2k_1" e "m3a_1…m3n_1":** incluem parteira tradicional, agente de saúde e "outro". Profissional é só médico ou enfermeira/parteira; a parteira auxiliar não existe no MICS6.
- **Crosswalk (listas reduzidas):** marcou como sem par no MICS6 o nº de consultas (o DHS tem `m14_1`), a vacina na gravidez, o pós-parto da mãe e do bebê, o peso ao nascer, a amamentação e os líquidos nos 3 primeiros dias (`MN33`, `MN36`-`MN39`). Marcou também `v150` como sem par.

## Scripts

Ficam fora do repositório, em `C:\Users\MEUCOMPUTADOR\AppData\Local\Temp\claude\s\395125270548\scratchpad\itens_comuns\`:

- `itens.py`: um registro por item, com variáveis, regra de recodificação, veredito e motivo.
- `compute.py`: gera este CSV e a checagem de ordem.
- `check_nomes.py`: checagem de nomes e colunas.
- `probe4.py`: os testes que sustentam os itens suspeitos.
