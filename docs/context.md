# afghan-women-analysis

## Project context document

*Final project for the Machine Learning course (PAM), Federal University of Paraíba (UFPB), Brazil, 2026.2. Version of December 14, 2026.*

This document gathers the context for this repository: why the project exists, what question it asks, which data we use, how reliable that data is, how each course concept fits into the work, and the rules we follow when handling the data.

## 1. Course scope and project goal

The Machine Learning course (2026.2) covered:

1. **Foundations:** introduction to AI; supervised vs. unsupervised learning.
2. **Data handling and understanding:** NumPy, Pandas, statistics.
3. **Preprocessing:** missing values, normalization, encoding.
4. **Supervised models:** KNN (classification), Decision Tree with pipeline, Linear Regression with pipeline.
5. **Model evaluation:** performance metrics.
6. **Neural networks and deep learning:** neural networks, backpropagation, MLP, CNNs (VGG).
7. **Unsupervised learning:** clustering algorithms.
8. **Optimization:** Genetic Algorithm.

The final project is an end-to-end machine learning pipeline on real data.

**Our goal** is to apply the concepts learned in the course to research a relevant and timely topic: **how the lives of women in Afghanistan changed before and after the Taliban returned to power in August 2021**. We want the project to be technically sound and to treat data quality honestly, since the data was collected under severe restrictions.

## 2. Research question

> **Revised on December 8, 13 and 14, 2026.** The team moved from a single model trained on 2015 and tested on 2022–23 to an analysis by axis (childbirth care, education, marriage and others): the three surveys are put on the same scale with Item Response Theory where common items allow it, and the results are explained with regression and clustering. See section 12. The original framing below is kept for reference.

The project compares **three snapshots** of Afghan women's lives: 2010–11, 2015 and 2022–23.

**Thesis:** the factors that predict an Afghan woman's situation (education, wealth, rural residence, age at marriage, phone ownership) changed in weight after 2021. A model trained on 2015 data should perform worse on 2022 data, and **where it fails shows which women lost the most**.

**Framing as a machine learning problem:**

> Supervised binary classification: given a woman's profile, predict an outcome in her life (for example, whether her most recent birth was attended by a skilled provider). Train on 2015 data, test on 2022–23 data, and use the drop in performance as a measure of social change (*dataset shift*).

Each row in the data is one interviewed woman, with features (X) and a known outcome (y). Illustrative example:

| Age | Province | Rural | Wealth quintile | Any schooling | Owns phone | Age at marriage | Skilled birth attendance (y) |
|---|---|---|---|---|---|---|---|
| 24 | Herat | yes | 2 | no | no | 16 | no |
| 31 | Kabul | no | 5 | yes | yes | 20 | yes |
| 19 | Kandahar | yes | 1 | no | no | 15 | no |

## 3. Target variables

| Target | Role | Available in | Why it matters |
|---|---|---|---|
| **Skilled birth attendance** (most recent birth in the last 2 years) | Primary | 2010–11, 2015, 2022–23 | Most reliable indicator; tied to the ban on training midwives and nurses (Dec 2024) |
| **Marriage before age 18** (women aged 20–24) | Secondary | 2010–11, 2015, 2022–23 | SDG indicator 5.3.1; expected to rise with girls out of school |
| **Female literacy** | Secondary | 2010–11, 2015, 2022–23 | Education is the strongest protective factor |
| **Phone ownership / internet use** | Optional | 2022–23 (earlier rounds to be confirmed) | Defines through which channel help can reach women |

**What cannot be compared:** attitudes toward domestic violence, household decision-making, contraception and well-being **are not in MICS 2022–23**. These topics only appear in the earlier surveys (2010–11 and 2015) and will not be compared over time.

## 4. Practical relevance

Predicting whether a woman's last birth was attended is not useful on its own, since the answer is already in the survey. The value lies in what the model makes possible:

1. **Showing that old maps are wrong.** Many organizations still plan aid using pre-2021 patterns. The project measures how much a "before" model fails today and where, showing which women are left off priority lists.
2. **Showing who lost the most.** National averages hide inequalities. Identifying the profiles and provinces that lost the most access is evidence for reports and funding.
3. **Designing short surveys.** The genetic algorithm finds the smallest set of questions that still identifies at-risk women in both periods, useful for quick phone surveys in a country where interviewing women is hard.
4. **Planning where aid reaches.** As a final step, the genetic algorithm can propose how to allocate a limited resource (for example, N community midwives) across provinces to cover the largest number of at-risk women.

**One-sentence summary:** "We identify the most vulnerable Afghan women, measure how that risk changed between 2015 and 2022, and propose how to allocate limited resources to reach them."

**Honest limit:** this is an academic project and will not be deployed in the field. But the problem, the method and the kind of result are the same ones used by humanitarian agencies and the World Bank (for example, poverty maps that estimate indicators where no survey exists).

## 5. How each course concept fits in

| Course block | Where it appears in the project |
|---|---|
| NumPy, Pandas, statistics | Reading and merging files (women, households, births); weighted descriptive statistics; province-level rates |
| Preprocessing | Harmonizing variables across the three surveys; handling missing values ("don't know"); one-hot encoding of province; normalization; train/test split by cluster |
| KNN | Baseline and interpretable classifier |
| Decision Tree with pipeline | Interpretable classifier; risk rules |
| Linear / Logistic Regression with pipeline | Classification (logistic) and province-level rates (linear) |
| Metrics | F1, ROC-AUC, confusion matrix, recall of the "no skilled attendance" class; 2015 vs. 2022 comparison |
| Neural networks (MLP) | Performance ceiling for the supervised models |
| CNN | Not a natural fit for tabular survey data; we state this choice explicitly |
| Clustering | Clustering the 34 provinces by their 2015 and 2022 profiles and seeing which ones "switched groups"; vulnerability profiles |
| Genetic Algorithm | Selecting the most stable feature set across periods; optionally, allocating resources across provinces |

## 6. Afghan women's lives in 2021–2026 (context)

### A deepening crisis

In 2025–2026 alone:

- criminal procedure decree (Decree No. 12, Jan 2026);
- decree on judicial separation that makes leaving forced marriages harder (Decree No. 18, May 14, 2026);
- Afghan female staff physically barred from UN premises since Sep 7, 2025;
- at least 30 women arrested in Herat for "dress code violations" (Jun 2026);
- books by women authors removed from libraries and teaching of human rights and gender studies banned;
- in Nov 2026, reports that clinics in Balkh were told to register women as "Bibi" instead of their names (not confirmed as national policy).

### Education

- Girls have been banned from school beyond grade 6 since 2021, and women from universities since Dec 2022. According to UNESCO, Afghanistan is the only country in the world that formally bans girls and women from education beyond primary level.
- Girls out of secondary school: 2.2 million (UNESCO, Aug 15, 2025); 2.4 million "as of 2026" (UNESCO); "more than 2.6 million" since 2021 (UNESCO/UNICEF, 2026). About 400,000 girls are added each school year.
- UNESCO projects "almost four million" girls without secondary education by 2030. Suspending higher education for women could cost up to US$9.6 billion by 2066.
- Alternative learning: UNESCO supports more than 26,000 learners in 2026, half of them women. Parents are steering daughters toward madrasas, clandestine home schooling or early marriage (UN Women, 2026).

### Health, midwifery and nursing

- In December 2024, women were barred from medical institutes (midwifery, nursing, laboratory, pharmacy, dentistry) by verbal order. About 35,000 students were affected (Ministry of Health source quoted by AFP).
- Elnakib et al. (*Lancet Global Health*, 2026) simulated scenarios using the Lives Saved Tool: use of maternal health services falls to 50–55% of current levels in the best case and to 33–35% in the worst; maternal mortality rises 29–41% (up to 4,509 additional maternal deaths by 2035); neonatal mortality 12–17%; child mortality 10–16%.
- Baseline maternal mortality: 521 per 100,000 live births in 2023 (UN MMEIG, 2025); 634 in 2020; 1,372 in 2000. Modeled values.
- Since 2007–08, skilled birth attendance rose from 24% to 67% and antenatal care from 31% to 76% (WHO, 2026), progress now at risk.
- In MICS 2022–23: skilled birth attendance of 61.1% in rural areas vs. 88.8% in urban areas; institutional delivery of 66.3%; only 6.2% received "good quality" antenatal care.

### "Vice and virtue" law (PVPV)

- Enacted on Aug 21, 2024. A woman's voice is now considered *awrah* (not to be heard in public), and women need a male guardian (*mahram*) almost whenever they leave home.
- Enforced by about 3,300 male inspectors, with committees in 28 of 34 provinces (UNAMA, 2025).

### Work and economy

- Bans on women working for NGOs (Dec 2022), the UN (Apr 2023) and beauty salons (Jul 2023), in sequence.
- Female labor force participation: 5.1% vs. 69.8% for men (ILO modeled estimate, 2025); 24% vs. 89% in UN Women's 2024 Gender Index, using a different definition.
- UN Women 2024 Gender Index: women's empowerment of 0.173 (global average for women: 0.607); gender parity of 0.237; 78% of young women not in education, employment or training.

### Internet

- In Sep 2025, fiber-optic internet was banned in at least 15 provinces and the country had its first nationwide blackout (Sep 29, 2025, about 48 hours). Women could not reach their *mahram* and students lost online classes (UNAMA).
- In MICS 2022–23, only 32.2% of women own a phone and 8.0% have used the internet.

### Forced returns from Iran and Pakistan

- In 2025, 1,800,100 people returned from Iran and 850,300 from Pakistan (UNHCR, as of Nov 29, 2025). Female-headed households are 9% of undocumented returnees and 30% of documented ones; only 10% of these households live in permanent shelter.

### Mental health, mobility and well-being

- UN Women (Apr–May 2026, n = 2,874): 7 in 10 women describe their mental health as bad or very bad; 52% leave home twice a month or less; 90% need male permission to go out.
- Gallup (2022): 98% of Afghan women were "suffering", and women's average rating of their life five years ahead was 0.9 (0–10 scale). In 2023, only 11% were satisfied with their freedom to choose what to do with their lives, the lowest ever recorded by Gallup. The de facto government called the poll "invalid".

### Child marriage and violence

- MICS 2022–23: 28.7% of women married before 18 and 9.6% before 15.
- MICS 2010–11: 92% of women thought a husband was justified in beating his wife for at least one reason.
- UN Women projects +25% child marriage and +45% adolescent pregnancy if the education ban continues.
- Women are almost four times less likely than men to access formal justice (UN, 2026). More than 193 service points for violence survivors closed in 2026 due to aid cuts.

### Decrees targeting women

- Georgetown (GIWPS): 166 decrees on women and girls as of Jun 2026. Afghan Witness: 191 restrictions between Jan 2022 and Apr 2026. UNESCO: "more than 70" as of Aug 2025.

## 7. Numbers that differ across sources

We always cite the source alongside the number.

| Indicator | Values found | Why they differ |
|---|---|---|
| Girls out of secondary school | 2.2M; 2.4M; 2.6M+ (UNESCO/UNICEF) | Accumulated cohorts and methodology |
| Decrees targeting women | 70+ (UNESCO); 136 (Femena); 166 (Georgetown); 191 (Afghan Witness) | Definition of "restriction" and period |
| Maternal mortality | 521 per 100,000 (MMEIG, 2023); 638 (scenario baseline in Razai et al., 2026) | Both modeled |
| Female labor force participation | 5.1% (ILO); 24% (UN Women) | Model vs. survey with a broad definition of work |
| Female employment after 2021 | Inactivity from 86% to 57% (World Bank AWMS) vs. employment 25% lower (ILO) | Phone survey with proxy respondent vs. rapid assessment |
| Child marriage | 28.7% (MICS 2022–23) vs. "one in two" (attributed to UNICEF by an Afghan outlet) | The second is inconsistent with MICS |

## 8. Data

### Primary datasets

| Dataset | Collected by | Access | Granularity | Period | Status |
|---|---|---|---|---|---|
| **MICS6 Afghanistan 2022–23** | UNICEF + NSIA | mics.unicef.org (free registration; SPSS) | Woman, household, child; 34 provinces | Sep 2022–Feb 2023 | Free download |
| **AfDHS 2015** | CSO + Ministry of Public Health + ICF | dhsprogram.com (access request, 24–48 business hours) | Woman, man, household, births; 34 provinces | Jun 2015–Feb 2016 | **Request submitted on Nov 30, 2026** |
| **MICS4 Afghanistan 2010–11** | CSO + UNICEF | mics.unicef.org; World Bank Microdata (catalog 1912) | Woman, household; regional only | Oct 2010–May 2011 | Free download |

### Optional and validation sources

| Source | Use in the project |
|---|---|
| ALCS 2016–17 (NSIA) | Optional: employment and decision-making before the Taliban; check license |
| AWMS / AGMS (World Bank, phone survey) | Triangulation with published tables |
| UN Women — 2024 Gender Index and 2025–2026 surveys | Context and external validation |
| Gallup World Poll | Context (well-being aggregated by sex) |
| MMEIG (WHO/UN) | Modeled maternal mortality series |
| UNESCO/UNICEF — Education Situation Report | Education context |
| *Lancet Global Health* (Elnakib et al., 2026) | Scenarios for the final simulation |

### Datasets we cannot use

- ***Survey of the Afghan People* (Asia Foundation):** microdata locked since 2021 due to "new risks", with no option to request access.
- **Afghan Witness:** the dataset of restrictions and incidents is not public; only the reports are.

### "Before × after" map

| Indicator (women) | MICS4 2010–11 | AfDHS 2015 | MICS6 2022–23 |
|---|---|---|---|
| Skilled / institutional delivery | Yes | Yes | Yes |
| Antenatal care | Yes | Yes | Yes |
| Age at marriage / child marriage | Yes | Yes | Yes |
| Education / literacy | Yes | Yes | Yes |
| Fertility | Yes | Yes | Yes |
| Woman's phone / internet use | To confirm | To confirm | Yes |
| Attitudes toward domestic violence | Yes | Yes | **Missing** |
| Experience of domestic violence | No | Yes | No |
| Household decisions / autonomy | No | Yes | No |
| Contraception | Yes | Yes | **Missing** |
| Well-being / mental health | — | — | **Missing** |

- MICS4 only supports regional estimates; the province-level comparison is **AfDHS 2015 × MICS6 2022–23**.
- MICS6 used a new sampling frame (2019, based on satellite imagery). Small differences between rounds may be design artifacts.
- MICS6 was collected **before** the midwifery training ban (Dec 2024); it measures the regime's early effects, not that ban's effects.

### Initial variable mapping

| Concept | DHS 2015 (standard recode) | MICS 2022–23 / 2010–11 |
|---|---|---|
| Province | v024 | HH module (confirm in dictionary) |
| Urban/rural | v025 | HH module |
| Wealth quintile | v190 | wealth index |
| Education | v106 | woman's education level |
| Literacy | v155 | literacy module |
| Age at first marriage | v511 | marriage module (MA) |
| Skilled birth attendance | m3a–m3n | maternal health module (MN) |
| Sampling weight | v005 | wmweight |
| Cluster | v021 | cluster identifier |

## 9. Provenance and reliability

### MICS6 2022–23 (UNICEF + NSIA)

- **Collected by:** NSIA, the statistics office under the de facto authorities, with UNICEF. Protocol approved by NSIA's technical committee (Jul 2022); questionnaire customized "in consultation with the NSIA team"; report reviewed by UNICEF's regional office and headquarters.
- **Size:** 23,213 households (99.8% response) and 44,341 of 44,874 eligible women (98.8%).
- **Fieldwork:** Sep 2022–Feb 2023, with a 6-week suspension for security reasons. 10 of 982 enumeration areas not visited.
- **Teams:** 34 teams. Each female team member was accompanied by a *mahram*. There were female interviewers, which is essential in the Afghan context.
- **Missing modules:** attitudes toward domestic violence, contraception, victimization and life satisfaction. UNICEF does not explain the absence; we say "missing", never "censored".
- **Risks:** social desirability and fear; response rates near 100% may reflect difficulty refusing; self-report.
- **Verdict:** good for factual indicators (delivery, schooling, age at marriage, phone); weak for attitudes.

### AfDHS 2015

- 29,461 women, 10,760 men, 24,395 households in 956 clusters. The only one with experience of domestic violence.
- The DHS Program was terminated by the U.S. government in Feb 2025 and reopened with a 3-year Gates Foundation grant (Jul 2025, through 2028). Delays are possible.

### MICS4 2010–11

- 13,314 households and 21,290 women. 67 areas not visited due to insecurity (bias against areas under Taliban influence). Regional only.

### Modeled estimates

- Maternal mortality and labor force participation are mostly **modeled** for Afghanistan. We do not treat them as observed data.

## 10. Data quality audit

This is part of the project itself. Our answer to "how do you know this data is reliable?" is: **we don't assume it; we test it.**

1. **Age heaping:** Whipple and Myers indices by province and round, compared with Appendix D of the UNICEF report.
2. **Date completeness:** share of complete birth and marriage dates, by province.
3. **Interviewer effect:** variance of sensitive answers across interviewers within the same province.
4. **Non-response and coverage:** rates by province and unvisited areas.
5. **Internal consistency:** age at first birth lower than age at marriage; sex ratio at birth outside 1.03–1.07.
6. **Temporal plausibility (placebos):** variables that should not change much (housing materials, household size) should be stable between 2015 and 2022.
7. **Triangulation:** comparing indicators across MICS6, AWMS, UN Women and modeled estimates.

## 11. Methodology

> **Revised on December 8, 13 and 14, 2026:** see section 12 for the current approach. Steps 1 (harmonization) and 2 (audit) still apply.

1. **Harmonization:** dictionary of variables with identical or near-identical wording across the three surveys; sampling weights.
2. **Audit** (section 10).
3. **Supervised models:** KNN, Decision Tree, Logistic/Linear Regression and MLP, all as pipelines (`ColumnTransformer` + model). Train on 2015, test on 2022–23. Cluster-based validation.
4. **Change analysis:** performance drop per target; error by subgroup (rural/urban, wealth quintile, education, province); placebos.
5. **Clustering:** provinces by their 2015 and 2022 profiles; which ones switched groups.
6. **Genetic algorithm:** binary chromosome (which features are included); fitness = F1 in both periods, penalized by the number of features. Optional: resource allocation across provinces.
7. **Final simulation (optional):** apply the *Lancet Global Health* scenarios to the highest-risk women.

**Plan B:** if AfDHS 2015 access is not granted by day 4, compare MICS4 2010–11 × MICS6 2022–23 (regional level) and keep the rest.

## 12. Roadmap (team meeting, December 8, 2026)

This section records what the team decided after exploring the data. Where it differs from sections 2, 3, 5 and 11, **this section prevails**.

### Where the data stands

- Three surveys: two from UNICEF (MICS4 2010–11 and MICS6 2022–23) and one from the DHS Program (AfDHS 2015).
- MICS6 has about 5,000 raw variables across its files, and about 3,000 of them are completely empty. Removing the near-empty columns brought it down to about 2,000; further cleaning brought it to about 422.
- **Low fill is not bad data.** Most sparse columns belong to conditional blocks: birth questions only for women with a birth in the last 2 years, marriage questions only for ever-married women, schooling questions only for women who attended school. The relevant conditional columns are kept.
- Multiple-choice questions (for example `MN19A`–`MN19Y`, who assisted at delivery) are stored as text and look 100% filled, because an option not mentioned is an empty string. Their fill rate does not mean much.
- **Variables of interest:** age at first marriage; frequency of watching TV, reading newspapers or magazines and listening to the radio; phone access; menstrual hygiene (MICS6 only).
- **Dropped from MICS6** (women's file):
  - computer and spreadsheet skills (`MT5`, `MT6A`–`MT6I`; about 0.7% filled);
  - area-specific wealth indices (`windex5u`, `windex10u`, `wscoreu`), since the national index covers them;
  - questions already summarized by derived variables (`MA5`, `MA6`, `MA11`, `WB6A`, `WB6B`, `WB7`, covered by `MSTATUS`, `WAGEM` and `welevel`).

  Dropping means not loading these columns in the analysis; the raw `.sav` files are never changed.

### Approach

- **Goal:** compare the control exercised over women before and after the Taliban returned to power.
- **Narrative backing:** the historical context (section 6) frames the results. For example, falling phone access together with more early marriage points to more control.
- **One pipeline per dataset.** Each survey gets its own training pipeline, and the three outputs are compared at the end.
- **Derived factors.** Each dataset produces derived variables, such as *freedom of access to media* (internet + TV + phone), *quality of life* and *access to health*.
  - A variable that exists in only one survey may enter that survey's index without existing in the others (for example, menstrual hygiene in MICS6).
  - The three datasets are normalized with the same parameters, not necessarily with the same columns.
- **Supervised step** (dropped on December 13, see the update below). The team hand-labels about 1,000 rows per dataset with the factor, trains the model on them, and the model predicts the factor for the remaining rows (20,000+ per dataset).
- **Final comparison:** charts of the factors across the survey rounds (2010–11, 2015 and 2022–23).

### Next steps

1. **Define the factors to derive from each dataset** (freedom, quality of life, media access, health access and so on) before moving on to the model.
2. **Finish the variable selection in MICS6:** review the columns in doubt before dropping them, and keep the relevant conditional ones.
3. **Check the final presentation requirements with the professor.** No document was found; the current guidance is to use what was taught in class.

### Update (team meeting, December 13, 2026)

Where this update differs from the December 8 roadmap above, **this update prevails**.

**Decisions:**

- The model is trained on **AfDHS 2015 and MICS6 2022–23** only. MICS4 2010–11 does not enter the model.
- Features without an equivalent in the other survey **stay out of the model** and appear only in the exploratory analysis, as context.

**Features.** The group's feature proposal (December 9) lists 9 derived features. Each one is an index built from several columns with a fixed, documented rule: each component becomes 0 or 1, and the feature is the mean of the components available in that survey (0 to 1).

| Feature | 2010 | 2015 | 2022 | Use |
|---|---|---|---|---|
| 1. Childbirth care | yes | yes | yes | Level and inequality |
| 2. Access to health care | — | yes | little | Inequality; may merge into 1 |
| 3. Media and information | — | yes | yes | Level and inequality |
| 4. Education | yes | yes | yes | Level and inequality |
| 5. Marriage and marital control | yes | yes | yes | Level and inequality |
| 6. Decision-making autonomy | — | yes | — | Portrait of 2015 |
| 7. Own resources | — | yes | little | Portrait |
| 8. Norms and violence | yes | yes | — | Trend before the Taliban |
| 9. Reproductive health | little | yes | little | Partial |

- The proposal suggests features 1, 3, 4 and 5 to measure the change between 2015 and 2022; 6 and 8 as a portrait of before; phone and internet as a portrait of after.
- MICS6 has little data on health access, own resources and reproductive health, so perhaps only one or two of these will be used. A feature built from columns filled for less than half of the women is hard to use.
- In 2022, age at marriage and the education of adult women reflect events before the Taliban. To capture the post-2021 period, these features look at the youngest women or at recent events (births after August 2021).
- The comparison across years uses only the **core** version of each feature (items present in both surveys). The extended version (core plus survey-specific items) enriches the analysis of each year.
- Normalizing each survey separately (z-score) would set every year's mean to 0 and erase the change over time. Features stay on the fixed 0–1 scale.

**Models.** Since each feature is calculated by rule for every row, the hand-labeling of about 1,000 rows per survey (December 8) is dropped: a model trained on those labels would only relearn the labelers' rule. Machine learning comes in to explain and to group:

- **Who has a higher or lower feature:** multiple linear regression (feature ~ age, education, wealth, urban/rural, province), one model per survey, comparing the coefficients between 2015 and 2022.
- **Which profiles of women exist:** clustering of women by their features, in each year. The method to compare clusters across years is still open.
- **Whether the feature changed:** weighted means by year and by group, in charts.

**AfDHS 2015-only themes (outside the model).** Decisions, the husband's control, violence by the husband, norms on wife-beating, barriers to health care and own resources exist only in 2015 (norms also in 2010). They are shown as a portrait of life before 2021:

- weighted percentages only, nationally and by urban/rural, wealth, education and age group; violence is not shown by province;
- the violence and control questions use their own weight (`d005`), since they went to one woman per household, interviewed in private; estimates based on fewer than 25 women are hidden;
- norms are the only trend: MICS4 and the DHS ask the same 5 questions, and acceptance of wife-beating for at least one reason fell from 93.9% (2010–11, ever-married women) to 80.6% (2015); MICS6 did not ask it;
- bridge to the model: in 2015, women with less education reported more violence by the husband (57.8% with no education vs. 40.3% with secondary or more) and more often needed permission to see a doctor (54.1% vs. 27.5%).

The presentation plan, the first numbers and the answers to expected questions are in [temas_so_dhs_PT.pdf](temas_so_dhs_PT.pdf) (Portuguese). The numbers still need to be checked against the AfDHS 2015 report (FR323).

**Presentation to the professors.** Planned for Tuesday, possibly online; the team may ask to move it to December 16. The professors expect the data treatment to be justified: the team must explain why a survey is left out of the model and why it is still analyzed. The academic, documented origin of the data (UNICEF and the DHS Program) is worth highlighting.

**Next steps:**

1. **Marcus Vinicius:** design the model structure for AfDHS 2015 and MICS6 2022–23.
2. **Maria Clara:** analyze in Colab the overlap of the features with little data and suggest which to use.
3. **Beatriz:** define how to present the AfDHS 2015-only themes outside the model (done: [temas_so_dhs_PT.pdf](temas_so_dhs_PT.pdf)).
4. **All:** replace every "to confirm" in the feature recipes with checked codes, and recode the MICS6 multiple-choice items (`MN3*`, `WM11A*`) to 0/1.

### Update (team meeting, December 14, 2026)

Where this update differs from the earlier ones above, **this update prevails**.

**Decisions:**

- The analysis is done **by axis first** (childbirth care, education, marriage, marital control and so on). The main focus of the presentation will be chosen from the results.
- The three surveys (2010–11, 2015 and 2022–23) are put on the same scale with **Item Response Theory (IRT)**, wherever an axis has common items linking the years. MICS4 2010–11 is therefore back in the analysis by axis.
- **Media and information** is analyzed for 2015 and 2022 only.
- The AfDHS 2015-only data on household decisions enter **last**, as an expository portrait of life before the Taliban.

**Why IRT.** The surveys ask different questions about the same theme. IRT works like the ENEM score: it combines the questions of one theme into one score per woman, and the questions common to the surveys (anchor items) link the years. The same score in different years means an equivalent condition. This is the answer to the question the professors will ask: *why can different questions become one column?*

- The meeting counted 93 questions common to the three years. Marcus's anchor analysis (branch `etapa1-parto`, `reports/harmonizacao/itens_comuns/resumo.md`) checks which of them can actually link the surveys, with a bar of 3 anchors per pair of surveys:
  - **passes in all three pairs:** childbirth care (12 anchors in the three surveys) and marriage (5);
  - **passes in one pair only:** media (2015 × 2022), norms and violence (2010 × 2015), reproductive health (2010 × 2015);
  - **does not pass:** access to health care, decision-making autonomy, own resources;
  - **education** passes by count, but its items are nested thresholds of one variable (attended school > 6 > 9 > 12 years), so an IRT score adds little over the education level itself.
- Nested items count as one ordinal item (local independence). For childbirth care, the anchors are the core of care (antenatal care, 4+ visits, blood pressure, urine and blood tests, skilled attendant, facility delivery); vaccines and breastfeeding enter as survey-specific items or go to a DIF test.
- IRT does not solve the fact that AfDHS 2015 interviewed only ever-married women: **comparisons across years use ever-married women only**. Analyses within one year may include never-married women.
- Education is the example: school level and attendance include all women and girls (household roster), and another part uses ever-married women aged 25–49. Never-married and married women differ a lot, because early marriage cuts schooling short.
- Marcus has started the IRT for childbirth care in the three surveys; education, marriage and the other axes come next.

**Cautions for interpretation:**

- Urban and rural women have very different childbirth outcomes. The data have province and urban/rural, so results are shown by both.
- The ban on training midwives and nurses (December 2024) came after MICS6 2022–23: the data cannot show any effect of it.
- The final analysis includes the history of the Taliban and Afghan women (Marcus's document and Maria Clara's research on laws, decisions and wars).
- Open question: whether never-married women have more freedom than married women. Maria Clara warned about Western bias; this needs historical study before comparing profiles. First, check which variables correlate with being married, to see where marital status matters.

**Integrated model vs. analysis by axis:**

- Maria Clara sees a final model that brings everything together (perhaps through clustering), or at least the two most similar surveys (2015 and 2022), as the project's differentiator.
- Marcus warned that merging everything into a single index loses explainability, and prefers simple models per axis.
- Avoid overengineering: many of the analyses are plain pandas.
- Forecasting the next survey is not feasible: three points in time, and the change is not linear.
- The team's reading is that the professors want the data well explored, even without a complex solution.

**Axes.** Of the 9 axes, 3 (such as violence) are not available in all the surveys, leaving 6. Childbirth care, education, and marriage and marital control have the three years.

**Next steps:**

1. **Marcus Vinicius:** push more tests and context to the `etapa1-parto` branch; send the IRT pipeline plan to the group.
2. **Maria Clara:** research the historical context (laws, decisions and wars that affected Afghan women); send the meeting transcription to the group.
3. **All:** each person takes one axis and analyzes it to see how far it goes.

### Update (marriage axis, Beatriz, December 14, 2026)

Results of Stages 1 and 2 of Marcus's pipeline ([docs/pipeline_plano.md](pipeline_plano.md)) for the marriage axis, on branch `etapa1-casamento`. Reports: `reports/etapa2/casamento_diagnostico.md` (the IRT test) and `reports/casamento/casamento.md` (the axis results). Where this update differs from the December 14 meeting above, it is a **proposal for the team to confirm**.

**Stage 1 (recipes).** Four anchor items in the three surveys, with the same weighted prevalences as Marcus's anchor table: age at first marriage (ordinal: 18+, 15–17, under 15), polygamy, husband 10+ years older, and daughter-in-law of the household head.

**Stage 2 (diagnosis): marriage does not become one IRT score.**

- The four items do not measure one thing: KR-20 of 0.02–0.06 in the three surveys (0.18–0.24 without daughter-in-law). By the plan's own criterion (at least 3 coherent items), the axis **does not go to IRT** and is reported **item by item**, the fallback the plan foresees.
- Daughter-in-law is a life stage, not marriage disadvantage: about 30% at ages 25–29, about 1% at 45–49.
- Reported age at marriage drifts across surveys within the same birth cohort: women born 1975–1985 report 53%, 48% and 42% married before 18. Comparisons of age at marriage among women 25–49 across surveys are not reliable (DIF).
- In AfDHS 2015 the husband's age (`v730`) comes mostly from the household roster (equal to `hv105` in 87% of cases); in MICS the woman reports it (16% "don't know" in 2010).
- One strong pattern within each year: women whose husband is 10+ years older are 3 to 5 times more likely to be in a polygamous marriage.

**Young women and the year after August 2021** (weighted, 95% cluster-bootstrap intervals in the report):

| Indicator | 2010–11 | 2015 | 2022–23 |
|---|---|---|---|
| Married before 18, women 20–24 | 40.3% | 34.8% | 28.7% |
| Currently married, girls 15–17 | 9.0% | 6.7% | 7.6% |
| Currently married, girls 15–19 | 19.8% | 16.9% | 16.4% |
| Polygamy, currently married 25–49 | 8.5% | 7.8% | 10.3% |

- Women 20–24 in 2022 turned 18 in 2016–2020: their marriages happened **before** August 2021.
- MICS6 marriage calendar: the first-marriage rate of single girls aged 15–17 fell from 53 per 1,000 per year (Aug 2020–Aug 2021) to 40 (Aug 2021–Aug 2022), continuing a decline since 2017. At 18–19 it returned to its 2019 level. One year only, and under-reporting of child marriage cannot be ruled out.

**Proposals for the team:**

1. **Who enters cross-year comparisons.** The December 14 rule (ever-married women only) cannot work for marriage, where "ever married" is always 100% among the ever-married. Proposal: for indicators whose value for never-married women is known (married before 18, currently married), use **all women** of the age group, putting never-married women back in AfDHS 2015 with the all-woman factor `awfactt` (or the household roster), as Marcus's plan proposes. Other axes keep the ever-married rule.
2. **Marriage stays out of the clustering of profiles by θ** (Flow B), since it has no θ. A regression can still use each item as the outcome.
3. **What goes where:**
   - main results, comparable across years: girls 15–17 and 15–19 currently married, married before 18 among women 20–24 (with the measurement caveat), polygamy, the MICS6 calendar, and norms on wife-beating (2010 × 2015 only);
   - within-year analyses: polygamy × age gap, urban/rural and wealth gaps in child marriage, and Maria Clara's question on what correlates with being married (MICS6);
   - expository only: the AfDHS 2015 portrait (decisions, autonomy, own resources, violence and marital control), age at marriage among women 25–49 across years (as the example of why we do not compare it), daughter-in-law by age.
4. **In the presentation,** state that the marriage items were tested and do not form one comparable measure, and why. This is a result, not a gap.

**Next steps (Beatriz):** check the young-women figures against the official reports (MICS4, AfDHS 2015 FR323, MICS6); urban/rural and wealth gaps in marriage before 18; the five norms items 2010 × 2015; the AfDHS 2015 expository table; Maria Clara's question.

### Update (marriage axis consolidated, Beatriz, December 14, 2026)

The marriage axis is **complementary** to the childbirth model, which is the main work. It now lives in **one notebook**, `notebooks/02_casamento.ipynb` (runs in about 30 seconds), with its report in `reports/casamento/casamento.md`:

- **Part A, marriage across the three surveys:** young women's indicators (married before 18 and 15 among women 20–24, currently married at 15–17 and 15–19), married before 18 by urban/rural and wealth, and who is currently married in 2022 by area, wealth and education.
- **Part B, the AfDHS 2015 portrait:** norms on wife-beating 2010 → 2015, who decides, barriers to health care, marital control, violence (types, by group, help-seeking), work and assets, marriage characteristics against all of these, and a correlation map.

**Archived and removed.** The IRT test notebook moved to `notebooks/arquivo/etapa2_casamento_tri.ipynb` (its report stays in `reports/etapa2/`). The separate notebooks for young women, the AfDHS 2015 exploration and the marriage-timing models were merged or dropped; the last versions are in commit `bde5637` (in the history of `main`), with `src/hazard.py` (person-period data, weighted Poisson rate regression, cluster bootstrap, weighted Kaplan-Meier).

**What the dropped analyses found** (MICS6, weighted, 95% cluster-bootstrap intervals). They stay out of the notebook because they add little to the axis, but the results hold:

- **First year after August 2021 (rate regression).** Girls 15–19 single, months at risk from August 2017 to August 2022 (515,651 person-months, 3,160 first marriages), with age, urban/rural, poorest 40% and province:
  - without a trend term, the year after the takeover had a 17% lower first-marriage rate (rate ratio 0.83, 0.74–0.92);
  - the rate was already falling about 8% a year (0.92 per year, 0.87–0.97); with the trend, the post-takeover year shows **no change** (1.02, 0.88–1.22);
  - with interactions, the fall at 15–17 was larger among rural poor girls (0.66, 0.53–0.88) and the rate at 18–19 rose among urban non-poor women (1.59, 1.10–2.16). Several comparisons at once: read as hints;
  - rural and poorest 40% each raise the rate by about 25% in all years;
  - area and wealth are measured at interview, after marriage (a married girl may live with her in-laws). Household head's education was dropped for the same reason: it gave a spurious protective effect.
- **Birth cohorts (Kaplan-Meier, MICS6).** Married before 18: 42.5% of women born 1978–82, 50.0% (1988–92), 41.1% (1993–97), 29.3% (1998–2002) and 19.0% (2003–07). Median age at marriage rose from about 18–19 to 21 for women born 1998–2002. The same cohorts in MICS4 2010–11 report different curves in **both** directions (born 1978–82: 54% before 18 in 2010, 43% in 2022; born 1988–92: 36% and 50%). This confirms that age at marriage is not comparable across surveys.
- **School and marriage (MICS6, girls 15–19).** School attendance fell by about half from school year 1400 (March 2021) to 1401 (March 2022), the first full year of the secondary-school ban: at age 15, 23.8% → 13.4%; at 17, 19.4% → 9.2%; at 19, 13.3% → 5.6%. Among girls single in August 2021:
  - 8.6% of those out of school in 1400 married afterwards;
  - 5.2% of those in secondary in 1400 who were out in 1401, against 1.7% of those who stayed in school;
  - with controls, girls who stayed in secondary had a 68% lower rate from March 2022 (0.32, 0.08–0.66), while girls who left were like girls already out of school (0.86, 0.41–1.52);
  - this is association, not proof: a girl may leave school because she is going to marry, and girls who stayed may come from provinces or schools that stayed open. These results belong to the **education axis**.
- Calendar dates: MICS6 months are Shamsi CMC with base 1200 (Sunbula 1400 = 2406, Hamal 1401 = 2413); interviews ran CMC 2419–2424. School-year questions WB9–WB12A are asked only of women up to 24 who ever attended school.

**Possible bridge with the childbirth model:** marriage before 18 leads to early first births, so it could enter the childbirth model as a covariate. Permission to seek care and not wanting to go alone (51% and 70% in 2015) are the other direct bridge.

### Update (three axes merged into main, December 15, 2026)

**What is in `main`.** Three pull requests were merged in this order, each with a merge commit so every author keeps their commits:

1. #2, Emyle: `notebooks/qualidade_do_parto.ipynb`, the **core model** (childbirth-care items → 2PL IRT score θ on one scale for 2010, 2015 and 2022 → regression of θ on the mother's profile, trained on 2010–2015 and tested on 2022). Care rises by about +0.73 SD from 2010 to 2022.
2. #3, Marcus: `notebooks/03_educacao.ipynb`, the **education axis** (schooling by cohort and sex, attendance, and a difference-in-differences estimate of the secondary-school ban: −6.4 points for girls 13–18), with tables and figures in `reports/educacao/` and `src/edu_analysis.py` for the household roster.
3. #1, Beatriz: `notebooks/02_casamento.ipynb`, the **marriage axis**, with `reports/casamento/`.

All feature branches were deleted after the merge. Work now starts from a new branch off `main`.

**Shared item recipes.** `config/receitas.csv` and `src/recipes.py` hold the recipes of all three themes. Each row has an `arquivo` column: `mulheres` (women's file) or `roster` (household members, used by education). A women's-file recipe can also read one roster variable written `hl.HL3`, joined by cluster, household and line number (used by "daughter-in-law of the head"). After `python -m src.recipes`, `scripts/check_etapa1.py` (childbirth and marriage) and `scripts/check_etapa1_educacao.py` must both print "Tudo certo".

**Childbirth notebook: review points still open** (checked on December 15; only the `head()` cell was removed):

- the "after the Taliban" test (section 32, conclusion 4) uses every MICS6 mother, but 3,456 of about 12,000 (29%) gave birth before August 2021: restrict it to births from CMC 2406 or call them "2022 mothers";
- the bootstrap uses a coarser model (21 grid points, B = 60) than the estimate (41 points), so the interval sits below the estimate (2022: 0.73, interval 0.64–0.76). Use 41 points and B ≈ 200;
- "slower 2010–15 (0.05/yr), faster after (0.07/yr)" sits next to "no evidence of a departure from the trend": soften the first;
- `RODAR_PYMC = True` by default installs PyMC and slows Run All;
- nothing is saved to `reports/`, so tables and figures vanish when nbstripout strips outputs: save the aggregates to `reports/parto/`;
- the file name has no number (suggest `01_qualidade_do_parto.ipynb`); the section 31 coefficients use only the 80% training set.

**Browse notebooks.** `01_main.ipynb` is a Colab copy of `00_browse_data_colab.ipynb`: same cells, plus an "Open in Colab" badge with a wrong path (the file is in `notebooks/`) and a cell ending in a bare `df`, which would show individual rows if saved from Colab with outputs. Recommendation: keep `00_browse_data_colab.ipynb` and delete `01_main.ipynb`.

**Open decision (Marcus):** five descriptive education items (`edu_frequentou`, `edu_6anos`, `edu_9anos`, `edu_12anos`, `edu_secundario`) still go to `respostas.parquet` with `ancora=nao`. Education is not planned for IRT, so they can stay or be dropped.

**Pandemic (caveat for every axis that uses MICS6 recall questions).** AfDHS 2015 and MICS4 are before COVID-19, and MICS6 fieldwork (October 2022 – February 2023) came after its worst phase. But MICS6 questions look back:

- childbirth: last birth in the two years before the interview, September 2020 – February 2023, which covers COVID waves in late 2020 and mid-2021, the takeover (August 2021) and the cut in health aid in late 2021. By birth quarter, births with a skilled attendant were 62–69% before the takeover and 65–71% after; the spread before is about as large as the change, so a small "after" gain may be recovery from the pandemic as much as anything else;
- marriage: the calendar year August 2020 – August 2021 is low at both ages, and the rise at 18–19 after August 2021 may include weddings postponed during the pandemic;
- education: schools were closed for over 7 months in 2020–2021, so school year 1400 was already disrupted (the education summary notes this).

With a single survey after 2021, the effects of the pandemic, the change of regime and the aid cut cannot be separated. Comparisons over long periods (for example marriage before 18 among women 20–24, whose marriages happened in 2012–2020) are barely affected.

**Final notebook (proposal).** Each axis keeps its full notebook and saves aggregated tables (CSV) and figures (PNG) to `reports/<axis>/` with stable names. The final notebook reads only those files and tells the story: childbirth first (core), then marriage and education. It needs no microdata, runs in seconds and avoids clashing variable names between notebooks. For this to work, agree on: the same chart style; "after the Taliban" = births or events from September 2021 (MICS6 CMC 2406); survey weights always; 95% intervals by cluster bootstrap; one summary sentence per axis.

## 13. Timeline (13 days)

- **Day 1:** access (AfDHS 2015 — already requested; MICS4 and MICS6); MICS6 questionnaires and report with Appendix D.
- **Days 2–3:** harmonization and sampling weights.
- **Days 4–5:** data quality audit.
- **Days 6–8:** models on AfDHS 2015 and MICS6 2022–23: regression and clustering on the derived features (see section 12).
- **Days 9–10:** province clustering and genetic algorithm.
- **Days 11–12:** simulation and triangulation table.
- **Day 13:** report, slides and rehearsal of tough questions.

**Suggested split (4 people):** (1) access and harmonization; (2) audit and descriptive statistics; (3) supervised models and metrics; (4) clustering, genetic algorithm and simulation.

## 14. Data use rules and ethics

- **DHS terms:** use the data only for this project; do not share it with unauthorized people (teammates must be listed as co-researchers on the DHS project or have their own account); store it securely; make no attempt to identify individuals, households or areas; do not redistribute the microdata; send a copy of the final report to references@dhsprogram.com.
- **Repository:** raw data **never** goes into Git. The data folder is in `.gitignore` from the first commit; only code, documentation and aggregated results are committed.
- **Hand-labeled rows:** the files with the manual labels (section 12) are individual-level data. They stay in the restricted Drive folder and never go into Git.
- **Results:** aggregated or province-level only; no maps finer than the province.
- **Model use:** the models are not a tool for screening individual women.
- **Contested sources:** when citing Gallup and UN Women, note that the de facto government disputes these figures.

## 15. Caveats

- There is no documentary evidence of Taliban vetoes on MICS6 questions; the missing modules are a fact, the reason is not.
- The MICS6 Appendix D values need to be extracted from the PDF by the team.
- Variables marked "to confirm" must be checked in the data dictionaries.
- The model describes and predicts; it does not estimate causation. The regime's effect cannot be separated from the economic crisis.
- Projections (*Lancet*, UN Women, UNESCO) are conditional scenarios, not facts.
- Surveys conducted under the Taliban may carry social desirability and coverage bias.
- There is no public individual-level microdata after MICS 2022–23.
- MICS6 childbirth, marriage and school-year questions cover 2020–2022, a period with the COVID-19 pandemic, the change of regime and the aid cut; one survey cannot separate them (see the update of December 15, 2026 in section 12).

## 16. Sources

### Microdata and documentation

- UNICEF — Afghanistan MICS 2022–23 report: https://mics.unicef.org/sites/mics/files/2024-08/Afghanistan%202022-23%20MICS_English.pdf
- UNICEF Afghanistan — MICS 2023 report: https://www.unicef.org/afghanistan/media/8426/file/MICS%20report%202023_v4_May%2011_compressed.pdf
- MICS — Afghanistan profile: https://mics.unicef.org/country-profiles/afghanistan/3746
- UNICEF — Afghanistan MICS 2010–11 report: https://mics.unicef.org/sites/mics/files/Afghanistan%202010-11%20MICS_English.pdf
- World Bank Microdata Library — MICS 2010–11 (catalog 1912): https://microdata.worldbank.org/index.php/catalog/1912
- GHDx — Afghanistan DHS 2015–2016: https://ghdx.healthdata.org/record/afghanistan-demographic-and-health-survey-2015-2016
- GHDx — Afghanistan MICS 2022–2023: https://ghdx.healthdata.org/record/afghanistan-multiple-indicator-cluster-survey-2022-2023
- GHDx — Afghanistan Living Conditions Survey 2016–2017: https://ghdx.healthdata.org/record/afghanistan-living-conditions-survey-2016-2017
- IHSN — ALCS: https://catalog.ihsn.org/index.php/catalog/8014
- DHS Program — Access instructions: https://dhsprogram.com/data/Access-Instructions.cfm
- DHS Program — News: https://dhsprogram.com/Who-we-are/News-about-the-DHS-Program.cfm
- IPUMS — DHS data again available to new users: https://blog.popdata.org/dhs-data-again-available-to-new-users/
- Australian Data Archive — Survey of the Afghan People: https://dataverse.ada.edu.au/dataset.xhtml?persistentId=doi:10.26193/VDDO0X

### Reports and studies

- UN Women — Five years on: Afghan women's futures at a crossroads: https://asiapacific.unwomen.org/sites/default/files/2026-09/af-20260505838-thematic-brief_five-years-on-afghan-womens-futures-at-a-crossroads_03.pdf
- UN Women — 2024 Gender Index: https://www.unwomen.org/sites/default/files/2025-06/gender-index-2024-afghanistan-en.pdf
- UN Women — Gender Alert (Aug 2025): https://www.unwomen.org/sites/default/files/2025-08/afghanistan-gender-alert-2025-08-en.pdf
- UNESCO — Five years on, full restoration of right to education: https://www.unesco.org/en/articles/five-years-unesco-calls-full-restoration-right-education-afghan-girls-and-women
- UNESCO — Afghanistan Education Situation Report 2025: https://articles.unesco.org/sites/default/files/medias/fichiers/2025/10/Afghanistan-eduction-situation-report-2025.pdf
- UNAMA — Human rights update Apr–Jun 2025: https://unama.unmissions.org/sites/default/files/english_-_unama_hrs_update_on_human_rights_in_afghanistan_april-june_2025_final.pdf
- OHCHR — Afghanistan's human rights situation (Mar 2026): https://www.ohchr.org/en/stories/2026/03/report-afghanistans-human-rights-situation-continues-deteriorate-dramatically
- UN News (Nov 2026): https://news.un.org/en/story/2026/11/1168844
- WHO — Trends in maternal mortality: https://iris.who.int/server/api/core/bitstreams/134361d5-5d49-45b4-a9dc-217520c7e79a/content
- World Bank — Afghanistan Welfare Monitoring Survey 3: https://thedocs.worldbank.org/en/doc/975d25c52634db31c504a2c6bee44d22-0310012023/original/Afghanistan-Welfare-Monitoring-Survey-3.pdf
- World Bank — Gender Data Portal, Afghanistan: https://genderdata.worldbank.org/en/economies/afghanistan
- UNHCR — Afghanistan situation: https://data.unhcr.org/en/situations/afghanistan
- Afghan Witness — Variation in the Taliban's implementation of restrictions (Aug 2026): https://www.info-res.org/app/uploads/2026/08/AW-Deep-Dive-Investigation-Variation-in-the-Talibans-Implementation-of-Restrictions-on-Women-and-the-Media-03-08-2026-Web.pdf
- Georgetown GIWPS — Taliban normalization and gender apartheid: https://giwps.georgetown.edu/2026/06/25/taliban-normalization-gender-apartheid-international-failure/
- Gallup — Freedom fades, suffering remains for women in Afghanistan: https://news.gallup.com/poll/514232/freedom-fades-suffering-remains-women-afghanistan.aspx
- Gallup — Suffering reaches unprecedented levels in Afghanistan: https://news.gallup.com/poll/391406/suffering-reaches-unprecedented-levels-afghanistan.aspx
- IODA — Taliban expands moral crackdown: https://ioda.inetintel.cc.gatech.edu/reports/taliban-expands-moral-crackdown-in-afghanistan-from-localized-internet-shutdowns-to-nationwide-shutdown/
- Reproductive Health (2026): https://link.springer.com/article/10.1186/s12978-026-02301-4
- BMC Medicine (2025): https://bmcmedicine.biomedcentral.com/articles/10.1186/s12916-025-04062-6
