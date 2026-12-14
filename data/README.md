# Data

This folder holds the raw and processed survey microdata on your own computer. **Everything here except this README is ignored by Git** and must never be committed.

Read [docs/context.md](../docs/context.md) first for what each survey is and why we use it.

## Rules (not negotiable)

- **No microdata in Git.** No `.zip`, `.dta`/`.DTA`, `.sav`, or derived CSV/Parquet files with one row per person. The DHS and MICS terms forbid redistribution. `.gitignore` blocks these files; never force-add them and never use Git LFS for them.
- **No individual rows in notebooks.** Notebook outputs such as `df.head()` count as microdata. `nbstripout` removes outputs on commit (see [Setup](#2-set-up-the-repository)); still, do not print individual rows in anything you share.
- **Aggregated results only.** Publish national or province-level figures only. Never try to identify people, households or clusters. No maps below the province.
- **No documentation PDFs in the repo.** Only links, in [docs/references.md](../docs/references.md).
- **Each person gets the data with their own access** (details below). Never pass files to anyone outside the list of authorized people.

## Who may access what

### AfDHS 2015

The DHS Program released the data for one registered research project:

> **Women's lives in Afghanistan before and after 2021: a machine learning comparison of DHS 2015 and MICS 2022-23**

| Person | Role |
|---|---|
| Beatriz Guimarães Pessôa | Account holder (the only one who can download from the DHS Program) |
| Maria Clara Dantas Torres | Co-researcher |
| Emyle dos Santos Lucena | Co-researcher |

- Co-researchers cannot download, but the account holder may share the downloaded data with them. That is why the DHS zip is in the shared Drive folder.
- The data may be used only for this registered project. Any other use needs a new registration.
- Anyone else must be added as a co-researcher on the project, or get their own approved DHS account, **before** getting access to the Drive folder.
- The authorization covers survey data only. We do not request GPS data (the project never goes below the province level).
- Redistribution is forbidden "either directly or within any tool/dashboard": apps and dashboards show aggregated results only.

### MICS6 2022–23 and MICS4 2010–11

The MICS terms require **each person to register and download the data themselves**. The MICS zips are **not** in the shared Drive folder.

## 1. Get the data

### AfDHS 2015 (from the shared Drive)

Google Drive folder **"afghan-women-analysis DATA"**, restricted to the three people above:

https://drive.google.com/drive/folders/1rlC46vTGBkrXiycUngaVDfC5LVIrSpu_

Download `AF_2015_DHS_12022026_930_266989.zip` (Stata format, about 50 MB). The folder also has the public documentation PDFs (MICS6 and MICS4 reports, AfDHS 2015 final report FR323, DHS 2015 household and woman questionnaires) and the DHS authorization letter. Never change the folder's sharing to "Anyone with the link".

### MICS (each person, with their own registration)

1. Go to https://mics.unicef.org/country-profiles/afghanistan/3746.
2. Log in (or register), then open **Datasets**.
3. Download:
   - `AFG_2022_MICS6_v01_M.zip` (MICS6 2022–23, about 21 MB)
   - `AFG_2010_MICS4_v01_M.zip` (MICS4 2010–11, about 4.7 MB)

## 2. Set up the repository

From the repository root:

```bash
python3 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
nbstripout --install
```

`nbstripout --install` is per clone: every team member must run it once. It uses the filters in `.gitattributes` to strip notebook outputs when you commit.

## 3. Extract the data

```bash
python scripts/setup_data.py \
    --dhs   ~/Downloads/AF_2015_DHS_12022026_930_266989.zip \
    --mics6 ~/Downloads/AFG_2022_MICS6_v01_M.zip \
    --mics4 ~/Downloads/AFG_2010_MICS4_v01_M.zip
```

The script extracts each zip (including the zip inside each MICS zip), checks the zip against the reference SHA-256 below, and confirms that every expected file is in place. Each argument is optional, and `python scripts/setup_data.py --check-only` only checks what is already there.

Expected layout:

```
data/
  README.md            <- this file (the only one in Git)
  raw/
    dhs2015/           <- AFIR71DT/ AFBR71DT/ AFKR71DT/ AFHR71DT/ AFPR71DT/ AFCR71DT/ AFFW71DT/
    mics6_2022/        <- hh.sav hl.sav wm.sav bh.sav ch.sav fs.sav (+ readme)
    mics4_2010/        <- hh.sav hl.sav wm.sav ch.sav (+ readme)
  processed/           <- harmonized files (also ignored)
```

The MICS zips have a zip inside a zip. If you ever extract them by hand:

- MICS6: `AFG_2022_MICS6_v01_M/AFG_2022_MICS6_Datasets/Afghanistan MICS6 Datasets.zip` → `Afghanistan MICS6 Datasets/Afghanistan MICS6 SPSS Datasets/*.sav`
- MICS4: `AFG_2010_MICS4_v01_M/AFG_2010_MICS4_Datasets/Afghanistan 2011 MICS_Datasets.zip` → `Afghanistan_MICS4_Datasets/Afghanistan MICS 2010-2011 SPSS Datasets/*.sav`

## 4. Checklist

- [ ] I am on the authorized list (for the AfDHS 2015 data).
- [ ] I registered on the MICS site and downloaded both MICS zips myself.
- [ ] I ran `nbstripout --install` in my clone.
- [ ] `python scripts/setup_data.py --check-only` says "All expected files are present."
- [ ] `git status` shows nothing under `data/` except this README.
- [ ] I read the harmonization pitfalls below.

## Using Google Colab

[`notebooks/00_browse_data_colab.ipynb`](../notebooks/00_browse_data_colab.ipynb) runs the whole setup in Colab and shows the files in interactive tables (sort, filter, page through). The repository is public (it holds no data), so Colab gets the code without any token:

[![Open In Colab](https://colab.research.google.com/assets/colab-badge.svg)](https://colab.research.google.com/github/beapessoa/afghan-women-analysis/blob/main/notebooks/00_browse_data_colab.ipynb)

One-time setup, in the Google account whose Drive has the data (it can be different from your GitHub account):

1. **AfDHS 2015:** the folder **afghan-women-analysis DATA** must be shared with your Google account.
2. **MICS:** upload your own MICS zips anywhere in **your own** Drive, without renaming them. Never put them in a shared folder. Only files you own are used for MICS.

Each time: open the notebook, check the setting below, *Runtime → Run all*, and allow access when Google asks. [`src/colab_data.py`](../src/colab_data.py) finds the zips by name and copies them to the runtime's temporary disk: first through the Google Drive API (works with folders shared with you), then by mounting Drive, and if both fail (*credential propagation was unsuccessful*, common with university accounts) by asking you to upload them, again in each session. When you finish, *Runtime → Disconnect and delete runtime* (this deletes the copies from Google's machine; your zips stay in Drive).

### Where Colab notebooks are saved

- **Day to day:** in the restricted Drive folder **afghan-women-analysis NOTEBOOKS**, shared only with the people listed under [DHS authorization](#who-may-access-what). Colab saves there automatically. See "How we work together" in the [main README](../README.md#how-we-work-together).
- **Final versions:** *File → Save a copy in GitHub*, **only with no outputs**.

In every notebook, tick *Edit → Notebook settings → Omit code cell output when saving this notebook* before running anything, and never untick it. New notebooks start with it off.

A GitHub check ([`scripts/check_repo.py`](../scripts/check_repo.py)) runs on every push and fails if a notebook has saved outputs or a data file was committed (aggregated CSVs are allowed only under `config/` and `reports/`, without identifier columns). It only catches a slip after the push: if it fails, tell the team at once, because the rows must then be removed from the Git history.

## Inventory

### AfDHS 2015 (DHS-7, "71" files, Stata)

Each folder has the `.DTA` data plus documentation (`.DCT`, `.DO`, `.MAP`, `.FRQ`, `.FRW`).

| Folder | Recode | Unit | Use in the project |
|---|---|---|---|
| `AFIR71DT/` | IR | Woman 15–49 (**ever-married only**) | Main file |
| `AFBR71DT/` | BR | Birth | Birth histories |
| `AFKR71DT/` | KR | Child under 5 | Delivery care per child |
| `AFHR71DT/` | HR | Household | Housing, household size (placebos) |
| `AFPR71DT/` | PR | Household member | Household roster |
| `AFCR71DT/` | CR | Couple | Not planned |
| `AFFW71DT/` | FW | Fieldworker | Interviewer profiles |

- No men's file (MR) and no GPS: we do not need them.
- **Read `AFIR71DT/AFIR71FL.DOC` before harmonizing:** it lists the Afghanistan-specific variables and differences from the standard recode.
- Variables labeled `na -` were not collected. In this survey that includes **mobile phone ownership (`v169a`), internet use (`v171a`) and the interviewer id (`v028`, `v805`, `hv018`)**: all are empty. Phone ownership therefore cannot be compared over time, and the interviewer-effect audit is possible only for MICS.

### MICS6 2022–23 (SPSS)

- `wm.sav`: 44,874 eligible women 15–49 (44,341 completed interviews, `WM17 == 1`), 248 variables.
- Also `hh`, `hl` (household members), `bh` (birth histories), `ch` (children under 5), `fs` (children 5–17).

### MICS4 2010–11 (SPSS)

- `wm.sav`: 22,053 eligible women (21,290 completed interviews, `WM7 == 1`).
- `HH7` is the **region** (8 regions); the province is the separate `province` variable.
- In `ch.sav`, the anthropometric measurements were removed by the government after an expert review found many implausible values (see `Read me_Afghanistan.txt`). A good example for the data quality audit.

## Key variables

Names checked in the files' metadata. The standardized versions are built by `src/harmonize.py`.

| Concept | AfDHS 2015 (IR) | MICS6 2022–23 (wm) | MICS4 2010–11 (wm) |
|---|---|---|---|
| Delivery assistance | `m3a_1`–`m3n_1` | `MN19A`, `B`, `F`, `G`, `H`, `X`, `Y` | `MN17A`, `B`, `C`, `F`, `G`, `H`, `X`, `Y` |
| Place of delivery | `m15_1` | `MN20` | `MN18` |
| Last birth in last 2 years | `v008 - b3_01 < 24` | `CM17` | `CM13` |
| Age at first union | `v511` | `WAGEM` (`MA11`) | `WAGEM` (`MA9`) |
| Literacy | `v155` | `WB14` | `WB7` |
| Mobile phone | not collected | `MT11`, `MT12` | not collected |
| Province | `v024` (34 provinces, despite the "region" label) | `HH7` | `province` (`HH7` = region!) |
| Urban/rural | `v025` | `HH6` | `HH6` |
| Wealth quintile | `v190` | `windex5` | `windex5` |
| Education | `v106` | `welevel` | `welevel` |
| Marital status | `v502` | `MSTATUS` | `MSTATUS` |
| Weight | `v005 / 1e6` | `wmweight` | `wmweight` |
| Cluster / stratum | `v021` / `v022` | `HH1` (= `PSU`) / `stratum` | `HH1` / `stratum` (in `hh.sav`) |
| Interviewer | not released | `WM5` | `WM5` |
| Completed interview | all rows (`v015 == 1`) | `WM17 == 1` | `WM7 == 1` |

## Harmonization pitfalls

`src/harmonize.py` handles these explicitly. Any analysis must state which choice it used.

1. **Different populations.** The AfDHS 2015 interviewed only ever-married women; MICS interviewed all women 15–49. Compare surveys with `ever_married_only(df)`, or use the DHS "all women" factors (`awfact*`, not implemented yet). For example, "married before 18 among women 20–24" is 52% in the DHS data only because all those women are ever-married; MICS6 gives 28.7% among all women 20–24.
2. **Delivery window.** MICS asks about the last live birth in the last 2 years. For the DHS we keep only the most recent birth within 24 months of the interview.
3. **Skilled provider.** MICS6 has no "auxiliary midwife" category; the AfDHS 2015 and MICS4 do. `skilled_birth` follows each survey's categories (doctor, nurse/midwife and, when available, auxiliary midwife); `skilled_birth_strict` uses only doctor and nurse/midwife, the categories all three share. Confirm the official definition in DHS FR323, section 9.1.1, and report both.
4. **Province codes.** The three surveys code provinces differently (numbers, zero-padded strings, "Maidan Wardak" vs. "Wardak"). Provinces are matched by name to one list of 34 names.
5. **Education levels.** MICS4 has only none / primary / secondary+, so `education` uses those three levels for all surveys.
6. **Literacy.** DHS counts "reads part of a sentence" as literate; MICS counts only "whole sentence". `literate` uses the stricter MICS rule (whole sentence, or secondary+ education) in all surveys.

### Checks against the official reports

With these definitions, `src/harmonize.py` reproduces the published MICS6 2022–23 figures: skilled birth attendance 61.1% rural and 88.8% urban, marriage before 18 among women 20–24 at 28.7%, and mobile phone ownership at 32.2%. The AfDHS 2015 and MICS4 figures still need to be checked against their reports.

## File checksums

Check that your files are identical to everyone else's:

```bash
shasum -a 256 ~/Downloads/AF_2015_DHS_12022026_930_266989.zip ~/Downloads/AFG_2022_MICS6_v01_M.zip ~/Downloads/AFG_2010_MICS4_v01_M.zip
```

| Zip | SHA-256 |
|---|---|
| `AF_2015_DHS_12022026_930_266989.zip` | `7d230dff25d5b1d9e381eda84da02bb68ee406f0dc40e832be7b96efaf55cb4b` |
| `AFG_2022_MICS6_v01_M.zip` | `725ad77a7d5dae01c099949f2962d3c5b13d1316c30bda5d3a021b6a2f4fce9d` |
| `AFG_2010_MICS4_v01_M.zip` | `92e0da69a6e654b0c2393a2854325730774b97a42c827cb188127554927e3704` |

Extracted data files:

| File | SHA-256 |
|---|---|
| `dhs2015/AFBR71DT/AFBR71FL.DTA` | `874171ed48fde1d31993660eb5478932e44aa3105f50a74b5ebc5c48ce8a791a` |
| `dhs2015/AFCR71DT/AFCR71FL.DTA` | `f8f2be6a1b076374318cffa6733f158b7ad201e717b7216b55e1d05afcc1805d` |
| `dhs2015/AFFW71DT/AFFW71FL.DTA` | `9d541eec44a02601fad0ba8b2d93e61f6e00e8699e1c4c3093e1244f812f790f` |
| `dhs2015/AFHR71DT/AFHR71FL.DTA` | `01145e96a549e44aa481a9e47ca9598afbaeb34200ea631c87de4e3be1819b5f` |
| `dhs2015/AFIR71DT/AFIR71FL.DTA` | `2dc126862bf7b77af484445b00af6f797ef2db45df75ae5a69f7149e5e1e640b` |
| `dhs2015/AFKR71DT/AFKR71FL.DTA` | `7a09c8112c58ccdbb90cad2dc028a0d80f54bdaf606cf28cab41f749415126f7` |
| `dhs2015/AFPR71DT/AFPR71FL.DTA` | `899a559c28e5568573cebfb1bbf17c7ee39f400c9de170099edbf89287dc407f` |
| `mics6_2022/bh.sav` | `9e6cfd63363670fe86b1038713f928a17f4d7816c73c1df5c16e1dae0064f6a1` |
| `mics6_2022/ch.sav` | `8ddf7fee5f124e6fe258ba6e365881ae30b615c22637c5b077de7b42e53bef1e` |
| `mics6_2022/fs.sav` | `c2f5e28bccbe0b65a9f0a940de8e736e65c8a54c0b57da2a32ff9b655edc8dd5` |
| `mics6_2022/hh.sav` | `4f6ddde0c411b3dc029db32a5f21169ea043aa4af943369c68a68672b8cee6f8` |
| `mics6_2022/hl.sav` | `0d676212a678619b91d715d076244d8097faa996049903714c5f21d13d0956a0` |
| `mics6_2022/wm.sav` | `df9950a02ec19217cf36e70e8d4ec4d9ba9f29b17aa373d3c6bc1810d88bf4e0` |
| `mics4_2010/ch.sav` | `c8370bc1c1a83df0ae75a1bc4369a150da2e2244aa571949948ff0754e1f94c6` |
| `mics4_2010/hh.sav` | `90f4bf630ec91fa99fd69f38b37a73fd45e7866e98424f0157d7617d4eae740b` |
| `mics4_2010/hl.sav` | `3368aa9bcf485bb11936f19518de817f80f6b21ee5d8fcb5d565d1e124e6220c` |
| `mics4_2010/wm.sav` | `0729083951e2f3409e941ae08922e69e4f437b67dd70e29ecb6d1ce31dc3484b` |

## When the project ends

- Send a PDF of the final report (and of any publication using the data) to references@dhsprogram.com.
- Send a copy to UNICEF (Global MICS Programme and UNICEF Afghanistan), as the MICS terms require. The MICS4 readme (`raw/mics4_2010/Read me_Afghanistan.txt`) also asks for copies to the Central Statistics Organization (now NSIA) and UNICEF Afghanistan.
