# Plano da pipeline — mulheres no Afeganistão 2010, 2015 e 2022

*13 de dezembro de 2026 · Marcus Vinicius*

> Transcrição do documento original do Marcus. O diagrama da visão geral foi convertido em texto.

## Objetivo e pergunta de pesquisa

Queremos comparar três pesquisas feitas no Afeganistão (2010, 2015 e 2022). Cada pesquisa faz dezenas de perguntas sobre um mesmo **tema** da vida das mulheres, como parto, educação ou casamento. Como os questionários não são idênticos, a pipeline resume cada tema numa nota única por mulher, o **θ** (*theta*), medida na mesma escala nos três anos. Com isso, entregamos quatro resultados fáceis de interpretar:

- se a média subiu ou caiu entre os anos;
- o tamanho da desigualdade dentro de cada ano;
- os perfis mais comuns de mulheres;
- quanto da mudança vem apenas de terem sido entrevistadas mulheres com perfis diferentes em cada pesquisa.

**Mesma escala** quer dizer mesma régua: θ = 1 em 2015 e θ = 1 em 2022 indicam o mesmo nível, como a nota do ENEM vale o mesmo em anos com provas diferentes. A nota é relativa, com a média de 2010 valendo 0; θ = 0,5 quer dizer meio desvio-padrão acima da média de 2010. Para apresentar, ela vira probabilidades das perguntas ("X% de chance de parto num estabelecimento") ou uma escala tipo ENEM, como explica a Etapa 5 em "Como traduzir o θ na apresentação".

Pergunta de pesquisa proposta para o grupo ajustar:

> Como mudaram a saúde materna, a educação e o casamento das mulheres afegãs entre 2010, 2015 e 2022, e a mudança de 2015 para 2022 se afasta da tendência que já existia antes do retorno do Talibã?

Essa pergunta define três escolhas: quais temas entram, qual grupo de mulheres faz sentido comparar e até onde podemos concluir. Com esses dados, há três níveis possíveis de conclusão:

| Nível | Afirmação | O que exige |
|---|---|---|
| Descrição | foi diferente em 2022 | medida na mesma escala e peso amostral |
| Comparação justa | mudou mesmo entre mulheres de perfil parecido | ajuste do perfil das amostras (Etapa 4) |
| Ruptura | a mudança após 2015 saiu da tendência anterior | os três anos na mesma escala, usando a tendência 2010–2015 como referência |

O terceiro nível é o máximo que três pesquisas com entrevistadas diferentes a cada edição permitem afirmar. Ele mostra se houve desvio na tendência, mas não prova causa e efeito.

## Visão geral

**As três pesquisas viram uma escala comum antes de qualquer análise.** A cadeia da esquerda roda uma vez por tema; a Etapa 4 corre em paralelo.

```
Dados brutos (zips de docs/ e harmonize.py)
  └─ Universo de cada tema (quem entra depende do indicador)
       ├─ Etapa 1 · Receitas (itens 0/1, substitutos juntos)
       │    └─ Etapa 2 · Diagnóstico (prevalência, coerência, ordem) ──► Retrato de um ano
       │         └─ Etapa 3 · TRI (θ e plausible values) ───────────► (se a Etapa 2 ou 3 não passar no critério)
       │              └─ θ ──┐
       └─ Etapa 4 · Comparabilidade (Fluxo D · classificador, pesos de reponderação;
                               roda junto com as Etapas 1 a 3) ── pesos ──┐
                                                                          ▼
          Etapa 5 · Análises e resultados
          nível e desvio da tendência · composição × mudança real · desigualdade no ano
          Fluxo A regressão · Fluxo B perfis (K-means) · Fluxo C boosting com SHAP
```

Cada tema passa pelas Etapas 1 a 3 até virar a nota θ, calculada pela Teoria de Resposta ao Item (TRI) — método estatístico que transforma respostas de um questionário numa nota comum. Se um tema falhar nos testes de qualidade ou na TRI, ele sai da comparação histórica e serve apenas como retrato de um ano. Em paralelo, a etapa de comparabilidade usa apenas características básicas das entrevistadas para calcular pesos que equilibram as amostras nas análises finais.

## Temas e populações

Dos 9 temas, só 3 têm perguntas suficientes nas três pesquisas: qualidade do parto, educação e casamento. Quem entra em cada análise muda conforme o indicador, porque a pesquisa DHS 2015 entrevistou apenas mulheres que já foram casadas.

| Tema | 2010 | 2015 | 2022 | Quem entra | Papel |
|---|---|---|---|---|---|
| 1. Qualidade do parto | sim | sim | sim | todas as mães 15-49 com parto nos últimos 2 anos | série dos 3 anos |
| 4. Educação | sim | sim | sim | todas as mulheres e meninas para nível e frequência escolar (pelo domicílio); casadas 25-49, ou todas em 2010 × 2022, para alfabetismo | série dos 3 anos |
| 5. Casamento e controle conjugal | sim | sim | sim | todas 15-49 para casou antes dos 18 e já casada; casadas 25-49 para controle conjugal | série dos 3 anos |
| 3. Mídia e informação | — | sim | sim | casadas 25-49 | comparação 2015 × 2022 |
| 8. Normas e violência | sim | sim | — | casadas 25-49 | tendência antes do Talibã, 2010 × 2015 |
| 2. Acesso à saúde | — | sim | pouco | entrevistadas de 2015 | desigualdade em 2015 |
| 6. Autonomia nas decisões | — | sim | — | entrevistadas de 2015 | retrato de 2015 |
| 7. Recursos próprios | — | sim | pouco | entrevistadas de 2015 | retrato de 2015 |
| 9. Saúde reprodutiva | pouco | sim | pouco | já casadas | parcial |

Na tabela, "sim" indica que existem perguntas sobre o tema. Para colocar anos diferentes na mesma régua, dependemos de **âncoras** — perguntas equivalentes feitas nas pesquisas comparadas. Se sobrarem menos de 2 ou 3 âncoras válidas após as Etapas 2 e 3, o tema vira retrato de um ano.

**Nem todo tema entra na análise conjunta dos anos.** Temas concentrados em 2015 ficam fora das análises que reúnem todos os anos, como o agrupamento de perfis (clustering). Como esses temas não existem ou têm poucas perguntas nos outros anos, a nota θ sairia imprecisa fora de 2015. Isso diminuiria artificialmente as diferenças entre grupos e deixaria o sentido da nota puxado apenas pelas perguntas de 2015.

| Situação | Tema | Âncoras encontradas | Uso |
|---|---|---|---|
| Três anos | 1. Qualidade do parto | 8 no núcleo de cuidado, ordem estável (Spearman 0,90 a 0,95) | série dos 3 anos |
| Três anos | 5. Casamento | 5, mas a idade informada ao casar oscila entre pesquisas | série dos 3 anos, com ressalva |
| Três anos | 4. Educação | várias, mas são faixas da mesma variável | usar faixas de estudo e alfabetização direto; a TRI ajuda pouco |
| Um par de anos | 3. Mídia | 3, só 2015 × 2022; jornal é raro (2,1% e 0,9%) | comparação 2015 × 2022 |
| Um par de anos | 8. Normas e violência | 5, só 2010 × 2015 | tendência antes do Talibã |
| Um par de anos | 9. Saúde reprodutiva | 4 em 2010 × 2015; 1 nos pares com 2022 | comparação 2010 × 2015 |
| Retrato de 2015 | 2. Acesso à saúde | 1 | só dentro de 2015 |
| Retrato de 2015 | 6. Autonomia e 7. Recursos | 0 | só dentro de 2015 |

Essa contagem veio do levantamento de perguntas em comum nas casadas de 25 a 49 anos, com peso amostral (`reports/harmonizacao/itens_comuns/`). Quando um tema tem perguntas extras em 2015, fazemos um teste: rodamos o modelo de novo só com as âncoras. Se a diferença entre os anos quase não mudar, as perguntas extras não distorceram a comparação. O agrupamento conjunto de perfis usa apenas temas disponíveis em todos os anos comparados.

**Regra de quem entra.**

- **Quando sabemos a resposta de quem nunca casou**, que em geral é zero (casou antes dos 18, já foi casada, nº de filhos): entram todas as mulheres. No DHS, corrigimos o total usando o fator `awfactt` do arquivo IR (que compensa a ausência de solteiras na entrevista individual). Com isso, 2015 fica entre 2010 e 2022 nos três indicadores testados.
- **Quando só vale para quem teve parto:** entram todas as mães, pois quase nenhuma mulher nunca casada teve parto. Diferenças de idade são ajustadas na Etapa 4.
- **Quando não sabemos a resposta de quem nunca casou** (alfabetismo, mídia, atitudes): entram apenas as casadas de 25-49 sempre que 2015 participa.

| Mulheres no arquivo e % alfabetizada, com peso | 2010 | 2015 | 2022 |
|---|---|---|---|
| Total | 21.290 | 29.461 | 44.341 |
| Nunca casadas | 6.419 (29,9%) | 0, não entrevistadas | 15.778 (43,7%) |
| Casadas 15-24 | 3.789 (10,3%) | 7.912 (19,4%) | 7.060 (27,5%) |
| Casadas 25-49 | 11.082 (5,8%) | 21.549 (7,2%) | 21.503 (13,9%) |

As casadas de 25 a 49 anos somam 54.134 do total de 95.092 mulheres e são o grupo menos escolarizado: quem fica de fora desse recorte é de 2 a 5 vezes mais alfabetizada.

**Três trilhas.**

- **Principal:** compara os 3 anos, usando os recortes da primeira tabela desta seção.
- **Jovem:** compara 2010 × 2022 apenas nos MICS, com todas as jovens de 15 a 24 anos (9.718 em 2010 e 21.315 em 2022).
- **Domicílio:** avalia a educação de todas as mulheres e meninas nos 3 anos pelo questionário domiciliar (DHS PR `hv106` / `hv121`; MICS4 hl `ED4A` / `ED5`; MICS6 hl `ED5A` / `ED9`). Análise central proposta no MICS6: comparar a mudança na frequência
escolar entre os anos letivos 1400 (antes do Talibã) e 1401 (depois), contrastando meninas em idade de ensino secundário com meninas do primário e com meninos (método de diferença-em-diferenças). Como o ano 1400 foi respondido de memória, falta conferir no dicionário para quem a pergunta valia.

**Ressalvas de tempo.**

- A escolaridade das adultas em 2022 foi concluída antes de 2021. Mudanças recentes aparecem nas jovens.
- "Casou antes dos 18" entre jovens de 20-24 anos em 2022 reflete casamentos anteriores a 2021, pois elas fizeram 18 anos entre 2016 e 2020. O sinal pós-2021 aparece na parcela de casadas entre 15-17 anos.
- A idade declarada ao casar muda entre pesquisas: na mesma geração (nascidas entre 1975 e 1985), o casamento antes dos 18 aparece como 54,3%, 48,7% e 43,0% nas três pesquisas. Parte dessa queda pode vir do jeito de relatar, e não de mudança real.

## Etapa 1 — Itens e receitas

Primeiro padronizamos as perguntas (chamadas de **itens**) das pesquisas. Cada tema vira uma tabela de "receita" indicando quais colunas de cada pesquisa formam cada item e como transformá-las em respostas 0/1 ou em faixas ordenadas. O resultado vai para o arquivo `receitas.csv`, com uma linha por item e pesquisa, contendo: tema, item, pesquisa, variáveis, regra, universo e âncora (sim/não).

Regras de padronização, iguais para todos os temas:

1. **Direção única.** Número maior sempre significa mais daquele tema.
2. **Opções que se substituem viram um item só.** Atendimento por médico ou enfermeira no pré-natal vira "pré-natal qualificado". Separados, eles andam em direções opostas: entre 2010 e 2022, consultas com médico caíram de 51% para 43%, enquanto com enfermeira subiram de 45% para 72%.
3. **Pergunta em que "mais" não significa "melhor" sai.** Por isso, a cesariana fica fora de qualidade do parto.
4. **Números abertos viram faixas claras.** O número de consultas pré-natais vira 0, 1 a 3 e 4 ou mais.
5. **Marcações de texto do MICS** (`''` = não marcado, letra = marcado, `?` = sem resposta) viram 0, 1 e dado ausente.
6. **Pergunta não aplicável vira ausente, nunca zero.** Se a mulher estava fora do público daquela pergunta, o valor fica vazio.
7. **Parear pelo texto da pergunta, nunca pelo código.** O código muda de sentido entre pesquisas: `WB4` é escolaridade no MICS4 e idade no MICS6.

Exemplo para qualidade do parto:

| Item | MICS4 2010 | DHS 2015 | MICS6 2022 | Papel |
|---|---|---|---|---|
| Fez pré-natal | `MN1` | `m2n_1`, invertida | `MN2` | âncora |
| Pré-natal qualificado | `MN2A` ou `MN2B` | `m2a_1` ou `m2b_1` | `MN3A` ou `MN3B` | âncora |
| 4 ou mais consultas | `MN3` | `m14_1` | `MN5` | âncora |
| Pressão aferida | `MN4A` | `m42c_1` | `MN6A` | âncora |
| Exame de urina | `MN4B` | `m42d_1` | `MN6B` | âncora |
| Exame de sangue | `MN4C` | `m42e_1` | `MN6C` | âncora |
| Parto com profissional | `MN17A` ou `MN17B` | `m3a_1` ou `m3b_1` | `MN19A` ou `MN19B` | âncora |
| Parto em estabelecimento | `MN18` | `m15_1` | `MN20` | âncora |
| Revisão pós-parto da mãe | não existe | `m62_1`, `m66_1` | `PN*` | suspeito: cai enquanto o parto em estabelecimento sobe |

**Critério para seguir:** nenhuma pendência ("a confirmar") nos itens escolhidos, todos os códigos conferidos no dicionário e um script verificando que cada coluna existe nos arquivos reais.

## Etapa 2 — Diagnóstico dos itens

Antes de estimar notas com TRI, fazemos quatro checagens simples em cada tema e pesquisa, sempre com peso amostral. Elas descartam perguntas problemáticas e mostram cedo se dá para comparar os anos.

| Checagem | O que se calcula | Sinal de problema |
|---|---|---|
| Prevalência | % de respostas "sim" em cada item | abaixo de 5% ou acima de 95%: quase todo mundo responde igual e o item diferencia pouco |
| Coerência interna | correlação entre itens e índice KR-20 (Kuder-Richardson 20) | correlação negativa ou KR-20 muito baixo: as perguntas não medem a mesma coisa |
| Unidimensionalidade | análise fatorial rápida (testa se há um único tema) | mais de um assunto misturado: o tema precisa ser dividido |
| Ordem de dificuldade | ranking dos itens, do mais comum ao mais raro | ordem muda entre pesquisas: sinal de que a pergunta mudou de comportamento (DIF) |

O que já descobrimos em qualidade do parto com os itens ainda separados:

- No parto, o ranking das perguntas é idêntico nas três pesquisas: pré-natal, parto em estabelecimento, enfermeira e médico.
- No pré-natal, manter médico e enfermeira separados deixa a correlação média baixa (entre 0,05 e 0,11), com pares de até −0,64. Ao juntar os dois na Etapa 1, o grupo principal mantém quase a mesma ordem nas três pesquisas (correlação de Spearman de 0,90 a 0,95). Vacina antitetânica e amamentação quebram essa ordem e saem do grupo principal.
- A cesariana parecia variar muito (13,1%, 4,0% e 8,5%) porque os dois MICS só fizeram a pergunta para partos em estabelecimento de saúde, enquanto o DHS perguntou sobre todos. Olhando para o mesmo público, as taxas ficam em 4,2%, 4,0% e 5,6%. Ela continua fora pela regra 3.

A etapa gera um relatório por tema com as quatro checagens e a lista de itens descartados com justificativa. Já temos o script de base para parto: `invariance.py`.

**Critério para seguir:** o tema avança para a Etapa 3 se mantiver pelo menos 3 itens coerentes entre si, sendo ao menos 2 ou 3 âncoras com a mesma ordem nas pesquisas comparadas. Se não atingir isso, vira retrato de um ano.

## Etapa 3 — Modelo de TRI

Por que usar TRI em vez de apenas somar respostas "sim"? Porque nem todas as perguntas aparecem nos três anos, e algumas indicam mais acesso ou autonomia do que outras. A TRI resolve isso calculando uma nota **θ** para cada mulher na mesma escala nos três anos. Ajustamos um modelo separado por tema, apenas com o público daquele tema, usando Python e a biblioteca PyMC (sem R).

### Como o modelo funciona

Pense em θᵢ como a nota da mulher *i* numa régua. Cada pergunta *j* tem duas propriedades: uma **dificuldade** (*bⱼ*) e uma **discriminação** (*aⱼ*). A chance de a mulher responder "sim" segue a fórmula:

$$P(y_{ij} = 1 \mid \theta_i) = \frac{1}{1 + e^{-a_j(\theta_i - b_j)}}$$

- **Dificuldade (*bⱼ*):** é a nota θ em que a chance de responder "sim" chega a 50%. Fazer pré-natal é comum (fácil); fazer exame de sangue é mais raro (difícil).
- **Discriminação (*aⱼ*):** mostra o quanto a pergunta separa quem tem nota alta de quem tem nota baixa. Uma pergunta com boa discriminação diferencia claramente quem recebeu bastante cuidado de quem recebeu pouco.
- **Perguntas em faixas:** itens ordenados (como faixas de consultas) recebem um ponto de corte para cada faixa, em vez de uma dificuldade única. Essa extensão se chama modelo de resposta graduada (GRM).

Três regras permitem alinhar os anos na mesma escala:

1. **As âncoras têm os mesmos valores de *a* e *b* nas três pesquisas.** Elas funcionam como pinos fixos que prendem as escalas dos anos umas às outras. Perguntas exclusivas de uma pesquisa têm parâmetros próprios.
2. **O ano de 2010 define a referência da escala.** Fixamos a média de θ em 0 e o desvio-padrão em 1 em 2010. O modelo estima a média e o desvio de 2015 e de 2022 em relação a essa base; a diferença entre as médias mostra a mudança de nível.
3. **Pergunta não feita simplesmente não entra na conta.** Organizamos a base em formato longo (uma linha por resposta observada). Se um item não foi perguntado naquele ano, não há linha para ele — assim, não precisamos inventar nem preencher dados faltantes.

O modelo procura os valores de θ, *a* e *b* que melhor explicam as respostas reais. Como o PyMC usa estimação bayesiana, ele sorteia milhares de valores compatíveis com as respostas de cada mulher, em vez de cravar um número único. Esses valores sorteados são os *plausible values* (notas plausíveis), que preservam a incerteza da medida. O peso amostral entra multiplicando o peso de cada mulher na conta.

### Por que PyMC

As bibliotecas prontas de TRI em Python, como `girth` e `py-irt`, não suportam múltiplos anos com âncoras e pesos amostrais ao mesmo tempo. No PyMC, escrevemos o modelo em cerca de quinze linhas e deixamos cada escolha explícita no código. O pacote NumPyro faz o mesmo com mais velocidade. Fora do Python, o Stata oferece o comando `irt` para vários grupos, mas é pago.

Esboço do modelo para itens binários (ainda não rodado nos dados):

```python
import pymc as pm
import pytensor.tensor as pt

# formato longo: uma linha por resposta
# y = 0/1; mulher, item = índices; peso = peso da mulher daquela linha
# ano_mulher = 0, 1 ou 2 para cada mulher (2010, 2015, 2022)
with pm.Model():
    mu = pt.concatenate([[0.0], pm.Normal("mu", 0, 1, shape=2)])         # 2010 = 0
    sigma = pt.concatenate([[1.0], pm.HalfNormal("sigma", 1, shape=2)])  # 2010 = 1
    z = pm.Normal("z", 0, 1, shape=n_mulheres)
    theta = pm.Deterministic("theta", mu[ano_mulher] + sigma[ano_mulher] * z)
    a = pm.LogNormal("a", 0, 0.5, shape=n_itens)   # discriminação
    b = pm.Normal("b", 0, 2, shape=n_itens)        # dificuldade
    eta = a[item] * (theta[mulher] - b[item])
    pm.Potential("respostas", (peso * pm.logp(pm.Bernoulli.dist(logit_p=eta), y)).sum())
    idata = pm.sample()
```

Nesse código, uma pergunta âncora usa o mesmo índice de item nas três pesquisas. Já uma pergunta exclusiva recebe um índice que só aparece em uma delas.

### Passos

1. Rodar o modelo usando todas as âncoras.
2. **Testar se alguma âncora muda de comportamento entre anos (teste de DIF).** Liberamos a âncora para ter parâmetros próprios em um ano e avaliamos a previsão com a métrica LOO. Se o ajuste melhorar muito, aquela pergunta não mede a mesma coisa nos dois períodos e deixa de ser âncora, virando item específico.
3. Rodar o modelo de novo só com as âncoras aprovadas.
4. Salvar 20 *plausible values* por mulher.
5. **Validar.** As curvas das âncoras precisam se sobrepor entre os anos, e o θ deve ter forte correlação com a média simples dos itens.

### Saídas

- tabela com a discriminação (*a*) e a dificuldade (*b*) de cada item;
- média e desvio-padrão de θ por ano, com intervalo de incerteza;
- 20 *plausible values* por mulher;
- gráfico com as curvas dos itens por ano.

**Critério para seguir:** manter pelo menos 2 ou 3 âncoras após o teste de DIF, com curvas sobrepostas. Faremos primeiro um piloto só com qualidade do parto; se não funcionar, voltamos para a média simples das âncoras validadas.

## Etapa 4 — Comparabilidade entre as amostras

**O problema.** Cada pesquisa sorteou mulheres de lugares diferentes. Se a amostra de 2022 tem mais mulheres de lugares com hospital perto, a taxa de parto com profissional sobe mesmo que nada tenha mudado na vida de nenhuma mulher. Parte da diferença entre os anos vem só de quem foi entrevistada. Esta etapa mede e separa essa parte.

**Exemplo com números inventados.** Urbanas têm 80% de parto com profissional e rurais 40%, nos dois anos. Em 2015, 20% das entrevistadas são urbanas; em 2022, 30%.

| | % urbanas | Média de parto com profissional |
|---|---|---|
| 2015 | 20% | 0,2 × 80 + 0,8 × 40 = 48% |
| 2022 | 30% | 0,3 × 80 + 0,7 × 40 = 52% |
| 2015 reponderado | 30% | 52% |

A média subiu 4 pontos sem nenhum grupo mudar. Para corrigir, cada urbana de 2015 passa a valer 1,5 (30 ÷ 20) e cada rural 0,875 (70 ÷ 80). Com esses pesos, a amostra de 2015 fica com 30% de urbanas, a média dá 52% e a mudança real é zero: os 4 pontos eram só composição.

De onde vêm esses pesos: peso = % do grupo no ano de destino ÷ % do grupo no ano de origem. Urbanas: 30% em 2022 ÷ 20% em 2015 = 1,5. Rurais: 70% em 2022 ÷ 80% em 2015 = 0,875. Conferindo: 20% × 1,5 = 30% e 80% × 0,875 = 70%.

**Por que um classificador.** Com uma variável só, o peso é uma divisão, como acima. Com idade, província, urbano e escolaridade ao mesmo tempo, são milhares de combinações, muitas com poucas mulheres, e a divisão célula a célula não funciona. O classificador faz essa conta de uma vez. Ele aprende, para cada perfil de mulher, a probabilidade *p* de ela ser da pesquisa de destino. Com as duas amostras somando o mesmo peso total, cada mulher da pesquisa de origem recebe:

$$w_{\text{novo}} = w_{\text{amostral}} \times \frac{p}{1-p}$$

Se um perfil é 3 vezes mais comum em 2022 que em 2015, *p* / (1 − *p*) dá 3, e as mulheres de 2015 com esse perfil passam a valer 3 vezes mais. Pesos extremos são cortados no percentil 99. É o método de DiNardo, Fortin e Lemieux (1996).

**Por que não basta a regressão.** A regressão do Fluxo A já controla essas variáveis. O peso serve para os resultados que não são regressão: a média por ano e a proporção de cada perfil.

**Como ler a tabela.** O AUC (a área sob a curva ROC) é a nota de acerto do classificador, de 0,5 a 1. Ele responde: pegando ao acaso uma mulher de cada pesquisa, com que frequência o classificador acerta qual é qual? 0,50 é cara ou coroa: as amostras têm o mesmo perfil. 1,00 é acertar sempre: os perfis não têm nada em comum. Medido com peso nas já casadas de 25 a 49 anos:

| Par | Só idade, escolaridade, riqueza e urbano | Somando a província |
|---|---|---|
| 2010 × 2015 | 0,61 | 0,73 |
| 2015 × 2022 | 0,60 | 0,70 |
| 2010 × 2022 | 0,66 | 0,74 |

Cada número é o AUC de um classificador. A coluna da esquerda vem de um classificador treinado só com idade, escolaridade, riqueza e urbano; a da direita, de outro treinado com essas mesmas variáveis mais a província. Os dois foram treinados nas casadas de 25 a 49 anos de cada par de anos.

Sem a província, o classificador acerta 60% a 66% das vezes: o perfil pessoal das mulheres muda pouco entre as pesquisas. Com a província, sobe para 70% a 74%: a maior diferença é de quais províncias vieram as entrevistadas. A hipótese, ainda não verificada, é que as áreas inacessíveis por segurança mudaram entre as rodadas.

**O que o peso resolve e o que não resolve.**

- Resolve diferenças de perfil nas variáveis que entram no classificador.
- Não resolve províncias presentes num ano só: não há com quem compará-las. Elas saem da comparação e são relatadas.
- Não resolve diferenças em características que nenhuma pesquisa mediu.
- Não entra no classificador o que a própria mudança afeta, como mídia, celular ou, na trilha jovem, escolaridade. Ajustar por elas apagaria o efeito que se quer medir.

**Não é fusão de dados.** Nenhuma mulher é copiada, pareada ou combinada com outra de outra pesquisa. Cada pesquisa fica com suas próprias mulheres e respostas; só o peso de cada uma muda.

**Checagens.**

1. Rodar o classificador de novo com o peso novo. O AUC tem de cair para perto de 0,50.
2. Sobreposição: os histogramas de *p* dos dois anos devem cobrir a mesma faixa.
3. *Love plot*: a diferença padronizada de cada variável entre os anos, antes e depois do peso, deve ficar perto de zero.

**Saídas:** um peso por mulher para cada par de anos comparado, em `pesos_comparacao.parquet`, e os gráficos de checagem. O protótipo do diagnóstico já existe, `discriminator.py`.

**Critério para seguir:** AUC reponderado abaixo de 0,55 e menos de 5% das mulheres fora da sobreposição. Se não fechar, a comparação daquele par fica só no nível descritivo.

## Dados prontos para o treinamento

Ao fim das Etapas 1 a 4, tudo fica em `data/processed/` e nunca entra no repositório. São quatro tabelas, ligadas pela coluna `id_mulher`.

| Tabela | Uma linha por | Colunas principais | Feita na |
|---|---|---|---|
| `mulheres.parquet` | mulher | id_mulher, pesquisa, ano, conglomerado, estrato, peso, idade, província, urbano, quintil de riqueza, escolaridade, já casada e uma marca por universo (parto recente, casada 25-49) | `harmonize.py` e Etapa 1 |
| `respostas.parquet` | mulher × item | id_mulher, tema, item, valor (0/1 ou faixa), âncora | Etapa 1, entrada da TRI |
| `theta.parquet` | mulher × tema × *plausible value* | id_mulher, tema, pv (1 a 20), θ | Etapa 3 |
| `pesos_comparacao.parquet` | mulher × par de anos | id_mulher, par, peso_novo | Etapa 4 |

Para treinar, as tabelas viram uma tabela larga por *plausible value*: uma linha por mulher, com covariáveis, pesos e um θ por tema. Exemplo ilustrativo, com valores inventados:

| id_mulher | ano | peso | urbano | quintil | idade | θ parto | θ educação | θ casamento | peso 2015→2022 |
|---|---|---|---|---|---|---|---|---|---|
| M6-00123 | 2022 | 1,8 | 0 | 2 | 31 | 0,42 | −0,10 | 0,05 | — |
| D-04567 | 2015 | 0,9 | 1 | 5 | 27 | 1,10 | 0,85 | 0,60 | 1,3 |
| M4-00890 | 2010 | 1,2 | 0 | 1 | 40 | vazio | −0,70 | −0,30 | — |

Vazio quer dizer fora do universo (a terceira mulher não teve parto recente), nunca zero. Cada modelo da Etapa 5 filtra as linhas do seu universo. Só tabelas agregadas, como os parâmetros dos itens e as médias por ano, vão para `reports/`.

**Quintil** é a faixa de riqueza do domicílio. Cada pesquisa ordena os domicílios por um índice de bens (água, luz, geladeira, tipo de casa) e os divide em 5 grupos com 20% das pessoas cada: 1 são os 20% mais pobres, 5 os 20% mais ricos. Como cada pesquisa monta o índice de um jeito, o quintil só se compara dentro de cada ano.

**Peso 2015→2022** é o peso da Etapa 4. Só a mulher de 2015 tem esse peso, porque é a amostra de 2015 que é reponderada para ter o perfil da de 2022. Ele não entra em todo modelo: só nos resultados que comparam anos sem regressão, que são a média por ano (mudança de nível e composição × mudança real) e a proporção de cada perfil (Fluxo B). A regressão, o boosting e o classificador usam só o peso amostral; os dois primeiros já controlam a composição pelas próprias variáveis.

## Etapa 5 — Análises e resultados interpretáveis

Cada análise responde a uma pergunta direta e gera um gráfico compreensível sem precisar conhecer TRI. Todas usam o peso amostral, os *plausible values* do θ e, nas comparações entre anos, o peso ajustado da Etapa 4.

| Resultado | Pergunta | Método | Gráfico |
|---|---|---|---|
| Mudança de nível | o tema melhorou ou piorou? | média de θ por ano, com intervalo | três pontos com intervalo e reta tracejada projetando 2010–2015 até 2022 |
| Composição × mudança real | quanto da mudança veio só do perfil das entrevistadas? | diferença bruta comparada à diferença com pesos ajustados | barra dividida entre efeito de perfil e mudança real |
| Desigualdade no ano | a distância entre grupos aumentou ou caiu? | diferença de θ médio entre urbanas e rurais e entre o quintil mais rico e o mais pobre, em cada ano | pontos com intervalo, por ano e por grupo |
| Quem tem mais ou menos | quais características ligam-se a notas maiores, e isso mudou? | regressão única juntando os anos: θ explicado por idade, escolaridade, riqueza, urbano e província, cruzados com o ano | efeitos estimados por ano, lado a lado |
| Perfis | quais perfis de mulher existem e qual o peso de cada um por ano? | K-means sobre os θ, com os anos juntos e na mesma escala, gerando de 3 a 5 perfis (Fluxo B) | barras empilhadas de 100% por ano |
| Deslocamento global | a distribuição inteira se moveu? | distância de Wasserstein entre anos, comparada a sorteios com anos embaralhados | curvas de distribuição sobrepostas |

Como ler os principais resultados:

- **Nível.** Se o ponto de 2022 cair sobre a reta projetada, a mudança seguiu o ritmo anterior. Se cair fora da margem dessa projeção, houve desvio. No teste inicial com dados brutos, o parto com profissional subiu de 35,6% para 48,4% e 67,0%, deixando 2022 dentro da faixa projetada.
- **Desigualdade.** É o resultado mais confiável, pois compara dois grupos que responderam ao mesmo questionário no mesmo ano. No teste inicial, a diferença urbana − rural em parto com profissional caiu de 40,4 pontos em 2010 para 37,4 em 2015 e 26,8 em 2022.
- **Regressão.** Rodamos uma única regressão com todos os anos juntos (em vez de modelos separados comparados no olho) porque o cruzamento com o ano já mede diretamente se o peso de cada característica mudou, com seu erro-padrão.
- **Perfis.** Os perfis são apenas resumos práticos dos dados, não categorias fixas da natureza. Só valem se continuarem aparecendo ao mudar o sorteio inicial (sementes) e ao reamostrar os dados.

**Como traduzir o θ na apresentação.** A escala de θ tem média 0 em 2010, o que diz pouco para o público geral. Para facilitar, convertemos a nota em chances reais nas perguntas, por exemplo: "a mulher típica de 2022 tem X% de chance de ter parto num estabelecimento de saúde, contra Y% em 2010". Também podemos reescalar a nota como no ENEM, definindo média 500 em 2010.

**Incerteza.** Calculamos cada estatística nas 20 notas plausíveis (*plausible values*) e combinamos os 20 resultados. A margem de erro respeita o sorteio da pesquisa em campo, reamostrando os setores geográficos visitados (conglomerados) em vez de mulheres isoladas.

**Trilha jovem, 2010 × 2022.** Compara porcentagens diretas nos dois MICS, sem usar TRI. Cuidado com as idades: quem tinha 20 a 24 anos em 2022 completou 18 anos entre 2016 e 2020, então "casou antes dos 18" nesse grupo reflete o período anterior ao Talibã. O indicador mais próximo do pós-2021 é a parcela de casadas entre jovens de 15 a 17 anos.

### Fluxos de treinamento

Quatro modelos explicam os resultados. Todos treinam na tabela larga, com peso amostral, e repetem o cálculo nos 20 *plausible values*. O erro-padrão vem de reamostrar conglomerados inteiros.

Cada fluxo junta `mulheres.parquet` com as outras tabelas pela coluna `id_mulher` e filtra as linhas do seu universo. A `respostas.parquet` só alimenta a TRI da Etapa 3; nenhum fluxo abaixo a usa.

| Fluxo | Tabelas | Linhas (quem entra) | Colunas de entrada | Alvo | Peso |
|---|---|---|---|---|---|
| A — Regressão | `mulheres` + `theta` (um tema, um *plausible value* por vez) | mulheres do universo daquele tema, nos anos em que ele existe | idade, escolaridade, quintil, urbano, província, ano | θ do tema | amostral |
| B — Perfis | `mulheres` + `theta` (todos os temas comparados) + `pesos_comparacao` | só mulheres com todos os θ; com parto, as casadas de 25 a 49 anos com parto recente (3.194, 7.469 e 8.837) | um θ por tema; o ano só para contar as proporções | nenhum: o agrupamento não tem alvo | amostral no ajuste; da Etapa 4 nas proporções |
| C — Boosting com SHAP | as mesmas do Fluxo A | as mesmas do Fluxo A | as mesmas do Fluxo A | θ do tema | amostral |
| D — Classificador da pesquisa | só `mulheres` | casadas de 25 a 49 anos dos dois anos do par | idade, escolaridade, quintil, urbano, província | ano da pesquisa | amostral; gera a `pesos_comparacao` |

**Fluxo A — Quem tem mais ou menos (regressão).**

- Entrada: um tema, os anos juntos, no universo dele.
- Modelo: regressão linear ponderada, θ ~ idade + escolaridade + quintil + urbano + província + ano + (urbano, quintil e escolaridade) × ano.
- Treino: uma regressão por *plausible value*; os 20 resultados são combinados pelas regras de Rubin.
- Saída: gráfico de coeficientes com intervalo, um ponto por ano. O coeficiente de urbano é a vantagem das urbanas em 2010; a interação urbano × 2022 é quanto essa vantagem mudou.
- Limite: mostra associação, não causa.

**Fluxo B — Perfis (agrupamento).**

- Entrada: só os temas dos anos comparados, e só mulheres com todos esses θ.
- Modelo: K-means com peso amostral, k de 3 a 5.
- Treino: os centros são ajustados uma vez, com os anos juntos, sobre a média dos 20 *plausible values*. Depois cada *plausible value* é classificado nesses mesmos centros. O k sai da silhueta; a estabilidade, de reamostragem (índice de Rand ajustado).
- Explicação: uma árvore de decisão rasa, de profundidade 2 ou 3, treinada para prever o perfil a partir dos θ, vira regras legíveis ("θ educação acima de 0,5 → perfil 3"). Um gráfico mostra o centro de cada perfil em probabilidades dos itens.
- Saída: barras empilhadas de 100% por ano, com peso amostral e com o peso da Etapa 4. A diferença entre as duas é a parte da mudança que vem só da composição.

**Fluxo C — Modelo flexível com SHAP (checagem da regressão).**

- Entrada: a mesma do Fluxo A.
- Modelo: gradient boosting (`HistGradientBoostingRegressor`) prevendo θ pelas covariáveis, com o ano como uma delas.
- Treino: validação cruzada por conglomerado, para a mesma comunidade nunca estar no treino e no teste.
- Explicação: valores SHAP dão a importância de cada característica e gráficos de dependência, por exemplo o efeito da idade ou de cada província.
- Uso: acha não linearidades e interações que a regressão não tem. Se contar outra história que o Fluxo A, a diferença é investigada antes de qualquer conclusão.

**Fluxo D — Classificador da pesquisa (Etapa 4).** Já descrito na Etapa 4. O SHAP desse classificador mostra quais características separam as amostras; hoje, a província.

## Organização do código e do trabalho

Cada etapa vira um módulo novo dentro de `src/`. Os arquivos `harmonize.py` e `load.py` não mudam, pois outros resultados do grupo já dependem deles.

| Arquivo | Etapa | O que faz |
|---|---|---|
| `config/receitas.csv` | 1 | guarda as receitas de todos os temas no controle de versão |
| `src/recipes.py` | 1 | lê as receitas e monta os itens 0/1 de cada tema |
| `src/diagnostics.py` | 2 | calcula prevalência, consistência, análise fatorial e ranking dos itens |
| `src/irt.py` | 3 | roda o modelo PyMC, o teste de DIF e gera os *plausible values* |
| `src/comparability.py` | 4 | roda o classificador, calcula pesos e gera gráficos de checagem |
| `src/analysis.py` | 5 | executa as seis análises e produz os gráficos finais |

Guardamos as receitas em `config/`, e não em `data/`, porque o `.gitignore` ignora tudo em `data/`. Já a nota θ de cada mulher é dado individual derivado: ela fica apenas em `data/processed/` e nunca sobe para o repositório, como exigem as regras do DHS e do MICS. Só tabelas resumidas e gráficos entram em `reports/`.

Todo script deve rodar do zero a partir dos arquivos compactados em `docs/` e entregar exatamente o mesmo resultado quando executado de novo.

**Ordem e divisão do trabalho:**

1. **Etapas 1 e 2, em paralelo por tema.** Cada pessoa fecha a receita e o diagnóstico de um tema: parto, educação, casamento e mídia.
2. **Etapa 3, piloto com uma pessoa.** Começamos por qualidade do parto e só levamos a TRI aos demais temas se o piloto passar no critério.
3. **Etapa 4, em paralelo com a 3.** Pode rodar junto porque não depende do θ.
4. **Etapa 5, depois das duas.** Une as notas e os pesos para gerar os resultados finais.

Alterações em código compartilhado passam pela revisão de outra pessoa antes de entrar, e qualquer mudança em `src/` deve ser combinada antes com a Beatriz, seguindo o acordo do grupo.

## Riscos e limites

A principal limitação é o tempo coberto: o MICS6 retrata apenas o primeiro ano do novo regime, então nenhum resultado descreve o regime inteiro.

| Risco | Efeito | O que o plano faz |
|---|---|---|
| DHS entrevistou só já casadas | anos não ficam diretamente comparáveis | usar o recorte de 25 a 49 anos e criar a trilha jovem só com os MICS |
| Partos do MICS6 cobrem 2020–2022 | o dado de 2022 mistura partos de antes e depois de agosto de 2021 | filtrar pela data apenas partos após agosto de 2021, aceitando amostra menor |
| Esquecer o peso amostral | inverte a conclusão: urbanas parecem cair de 26% para 17% sem peso, mas sobem de 18% para 27% com peso | tornar o peso obrigatório em todas as etapas |
| Cobertura por província muda entre pesquisas | confundir diferença de amostra com mudança real | aplicar a Etapa 4 e relatar províncias excluídas |
| Poucas âncoras num tema | não é possível alinhar as escalas dos anos | tratar o tema apenas como retrato de um ano |
| Tendência anterior com só dois pontos | o desvio de 2022 é um indício, não uma prova | limitar a conclusão a desvio de tendência, nunca causa |
| Índices de riqueza calculados de formas diferentes | o valor bruto não é comparável entre anos | usar apenas as faixas relativas (quintis) dentro de cada ano |
| Nota θ estimada com poucos itens | cria diferença artificial de dispersão entre anos | usar *plausible values* em vez de uma única nota fixa |
| Esboço do modelo ainda não testado | tempo de execução desconhecido | medir o tempo no piloto de parto antes de expandir |

A proibição dos cursos de parteira e enfermagem, em dezembro de 2024, ocorreu depois da coleta de todos os dados e não pode aparecer como efeito medido aqui.
