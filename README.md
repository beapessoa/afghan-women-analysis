# afghan-women-analysis

[![Check for microdata](https://github.com/beapessoa/afghan-women-analysis/actions/workflows/check-data.yml/badge.svg)](https://github.com/beapessoa/afghan-women-analysis/actions/workflows/check-data.yml)

Final project for the Machine Learning course (PAM), Federal University of Paraíba (UFPB), 2026.2.

We study how the lives of women in Afghanistan changed before and after the Taliban returned to power in August 2021, using three household surveys (MICS4 2010–11, AfDHS 2015 and MICS6 2022–23). The analysis goes axis by axis (childbirth care, education, marriage and others), with the surveys put on the same scale through Item Response Theory where common questions allow it ([docs/context.md](docs/context.md), section 12).

## Team

- Beatriz Guimarães Pessôa
- Emyle dos Santos Lucena
- Marcus Vinicius
- Maria Clara Dantas Torres

## Documentation

- [docs/context.md](docs/context.md): full project context (research question, targets, datasets, data quality audit, methodology, timeline, ethics). **Read this first.**
- [docs/contexto_afghan-women-analysis_PT.pdf](docs/contexto_afghan-women-analysis_PT.pdf): Portuguese version of the context document.
- [data/README.md](data/README.md): who may access the data, inventory, key variables, harmonization pitfalls and checksums.
- [docs/references.md](docs/references.md): survey reports and DHS/MICS documentation.

## Data rules

The microdata is **not** in this repository and never will be (the DHS and MICS terms forbid redistribution).

- **Never commit data:** no `.zip`, `.dta`, `.sav`, `.parquet` or other files with one row per person. CSVs are allowed only for **aggregated tables** (recipes, prevalences with their n) under `config/` or `reports/`.
- **Never save notebook outputs:** tables like `df.head()` are microdata.
- **Publish only aggregated results**, at national or province level.
- **AfDHS 2015:** only the authorized team members (see [data/README.md](data/README.md#who-may-access-what)), through the restricted Drive folder.
- **MICS:** each person registers and downloads it with their own account.

A GitHub check ([`scripts/check_repo.py`](scripts/check_repo.py)) fails on every push that contains notebook outputs or data files. It also fails on a CSV outside `config/` and `reports/`, or one with identifier columns (`caseid`, `HH1`, `LN`, cluster and the like) or more than 2,000 rows. If the badge above turns red, tell the team at once.

## How we work together

| What | Where | How it is saved | Who sees it |
|---|---|---|---|
| Data (zips) | Google Drive, folder **afghan-women-analysis DATA** | Uploaded once | Authorized team only |
| Day-to-day notebooks | Google Drive, folder **afghan-women-analysis NOTEBOOKS** | **Automatically** (Colab, like Google Docs) | Authorized team only |
| Shared code (`src/`, `scripts/`) | This GitHub repository | Commit and push | Everyone (public) |
| Final notebooks and results | This GitHub repository | *File → Save a copy in GitHub*, at the end | Everyone (public) |

- **Notebooks live in the shared Drive folder.** Everyone opens and edits them there, and Colab saves automatically. You can leave comments on cells.
- **Each person runs the code in their own Colab session.** The notebook text and code are shared; the tables you see when you run a cell are only yours. Run the setup cell each time you open a notebook.
- **Avoid editing the same cell at the same time.** Colab does not merge edits as well as Google Docs. Work in your own notebook or your own section, as split in [docs/context.md](docs/context.md) (section 13).
- **The shared code in `src/` changes only after telling the group** (for example "I'm changing the literacy definition"): it changes everyone's results. Beatriz makes those changes in the repository.
- **Every notebook must omit outputs when saving** (see below). Inside the restricted folder this is a safety net; on GitHub it is mandatory.

## Getting started in Google Colab

### One-time setup

Use the Google account whose Drive holds the data (it may be different from your GitHub account).

1. **AfDHS 2015:** the folders **afghan-women-analysis DATA** and **afghan-women-analysis NOTEBOOKS** must be shared with your Google account. Nothing else to do.
2. **MICS:** register at https://mics.unicef.org/country-profiles/afghanistan/3746, download `AFG_2022_MICS6_v01_M.zip` and `AFG_2010_MICS4_v01_M.zip`, and upload them anywhere in **your own** Drive without renaming them. Never put them in a shared folder.

The notebooks find the zips by file name, so nobody types paths. They get them in this order:

1. **Google Drive (API):** logs in with your Google account and downloads the zips. Works with folders shared with you.
2. **Google Drive (mount):** if the API fails, mounts your Drive and looks for the zips in *My Drive*.
3. **Upload:** if both fail (for example *credential propagation was unsuccessful*, common with university accounts), asks you to pick the three zips from your computer. You have to do this again in each session.

### Browse the data

1. Open [`notebooks/00_browse_data_colab.ipynb` in Colab](https://colab.research.google.com/github/beapessoa/afghan-women-analysis/blob/main/notebooks/00_browse_data_colab.ipynb). Check, top right, that Colab is using the Google account with the data.
2. *Edit → Notebook settings*: make sure **Omit code cell output when saving this notebook** is ticked.
3. *Runtime → Run all*. When Google asks, choose the account with the data and allow access (tick every permission box).
4. Step 2 prints `OK` for each zip, and step 3 ends with `All expected files are present.`
5. When you finish: *Runtime → Disconnect and delete runtime*. This deletes the copied data from Google's machine; your zips stay in Drive.

### Start a new notebook

1. In Google Drive, open the folder **afghan-women-analysis NOTEBOOKS** → *New → More → Google Colaboratory*.
2. **Before running anything**, *Edit → Notebook settings* → tick **Omit code cell output when saving this notebook**. New notebooks start with it off.
3. Name it with a number and a topic, for example `02_audit_age_heaping`.
4. Paste this setup into the first cell:

   ```python
   !git clone --quiet --depth 1 https://github.com/beapessoa/afghan-women-analysis.git /content/afghan-women-analysis
   %cd /content/afghan-women-analysis
   %pip install --quiet pyreadstat

   from src.colab_data import get_zips, extract
   zips = get_zips()   # Drive API, then Drive mount, then upload
   extract(zips)       # unzips into data/raw/ and checks the files
   ```

5. Then load the data in the next cells:

   ```python
   from src.harmonize import harmonize_all, ever_married_only, weighted_mean
   from src.load import load_dhs, load_mics6, load_mics4

   df = harmonize_all()                 # one row per woman, standardized columns
   comparable = ever_married_only(df)   # AfDHS 2015 only interviewed ever-married women
   ```

   The columns, their definitions and the pitfalls to keep in mind are in [`src/harmonize.py`](src/harmonize.py) and [data/README.md](data/README.md#harmonization-pitfalls).

### Publish a final notebook to GitHub

At the end of the project, or when a notebook is finished:

1. Confirm that *Omit code cell output when saving* is ticked, then *Edit → Clear all outputs* to be sure.
2. *File → Save a copy in GitHub* → repository `beapessoa/afghan-women-analysis`, branch `main`, path `notebooks/<name>.ipynb`, and a short commit message.
3. Check that the badge above is still green.

## Getting started on your computer

```bash
git clone https://github.com/beapessoa/afghan-women-analysis.git
cd afghan-women-analysis
python3 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
nbstripout --install
```

`nbstripout --install` strips notebook outputs on every commit; run it once in each clone. Then download the three zips and extract them:

```bash
python scripts/setup_data.py --dhs ~/Downloads/AF_2015_DHS_12022026_930_266989.zip --mics6 ~/Downloads/AFG_2022_MICS6_v01_M.zip --mics4 ~/Downloads/AFG_2010_MICS4_v01_M.zip
```

Details in [data/README.md](data/README.md).

## Repository layout

```
config/
  receitas.csv      item recipes: which variables become each 0/1 or ordinal item, per survey and file
data/               raw and processed microdata (ignored by Git, except data/README.md)
docs/               context and references
notebooks/
  00_browse_data_colab.ipynb   browse the raw and harmonized data in Google Colab
  01_main.ipynb                copy of 00 saved from Colab
  01_etapa1_parto.ipynb        Stage 1: childbirth-care items from the recipes
  qualidade_do_parto.ipynb     core model: childbirth-care items, IRT score and regression
  02_casamento.ipynb           marriage axis (complementary)
  03_educacao.ipynb            education axis (complementary)
  arquivo/                     archived notebooks (IRT test for marriage, Stage 1 education)
reports/            aggregated tables, figures and write-ups only, one folder per axis or stage
scripts/
  setup_data.py     extracts the survey zips into data/raw/ and checks the files
  check_repo.py     fails if a notebook has saved outputs or a data file is committed (runs on GitHub)
  check_etapa1.py   checks the childbirth and marriage items against verified prevalences
  check_etapa1_educacao.py   same for the education items
src/
  colab_data.py     get_zips() and extract() for Colab: Drive API, Drive mount or upload
  load.py           load_dhs(recode), load_mics6(file), load_mics4(file), with labels
  harmonize.py      one standardized women-level dataframe per survey
  recipes.py        applies config/receitas.csv; writes data/processed/ (python -m src.recipes)
  estimates.py      weighted percentages and ratios with cluster bootstrap
  diagnostics.py    Stage 2 checks of a theme's items (prevalence, coherence, one dimension, order)
  dhs_context.py    AfDHS 2015-only themes (decisions, control, violence, barriers, work)
  edu_analysis.py   harmonized household roster for the education axis
requirements.txt
```
