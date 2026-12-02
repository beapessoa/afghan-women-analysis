# afghan-women-analysis

Final project for the Machine Learning course (PAM), Federal University of Paraíba (UFPB), 2026.2.

We study how the lives of women in Afghanistan changed before and after the Taliban returned to power in August 2021, using three household surveys (MICS4 2010–11, AfDHS 2015 and MICS6 2022–23). Models trained on 2015 data are tested on 2022–23 data, and the drop in performance shows where women's situation changed the most.

## Documentation

- [docs/context.md](docs/context.md): full project context (research question, targets, datasets, data quality audit, methodology, timeline, ethics). Read this first.
- [docs/contexto_afghan-women-analysis_PT.pdf](docs/contexto_afghan-women-analysis_PT.pdf): Portuguese version of the context document.
- [data/README.md](data/README.md): how to get the data, who may access it, expected layout, key variables and harmonization pitfalls.
- [docs/references.md](docs/references.md): survey reports and DHS/MICS documentation.

## Repository layout

```
data/               raw and processed microdata (ignored by Git, except data/README.md)
docs/               context and references
notebooks/
  00_browse_data_colab.ipynb   browse the raw and harmonized data in Google Colab
scripts/
  setup_data.py     extracts the survey zips into data/raw/ and checks the files
  check_repo.py     fails if a notebook has saved outputs or a data file is committed (runs on GitHub)
src/
  load.py           load_dhs(recode), load_mics6(file), load_mics4(file), with labels
  harmonize.py      one standardized women-level dataframe per survey
requirements.txt
```

## Getting started

**In Google Colab:** open [`notebooks/00_browse_data_colab.ipynb`](https://colab.research.google.com/github/beapessoa/afghan-women-analysis/blob/main/notebooks/00_browse_data_colab.ipynb) and follow "Using Google Colab" in [data/README.md](data/README.md).

**On your computer:**

```bash
python3 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
nbstripout --install
```

Then get the data and run `scripts/setup_data.py` as described in [data/README.md](data/README.md). In Python:

```python
from src.harmonize import harmonize_all, ever_married_only, weighted_mean

df = harmonize_all()            # AfDHS 2015 + MICS6 2022-23 + MICS4 2010-11
comparable = ever_married_only(df)
```

## Data rules

The microdata is **not** in this repository and never will be. In short: no data files or individual rows in Git (including notebook outputs), only aggregated national or province-level results, AfDHS 2015 data only for the authorized team members, and each person downloads the MICS data with their own registration. The full rules are in [data/README.md](data/README.md).
