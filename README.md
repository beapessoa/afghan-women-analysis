# afghan-women-analysis

[![Check for microdata](https://github.com/beapessoa/afghan-women-analysis/actions/workflows/check-data.yml/badge.svg)](https://github.com/beapessoa/afghan-women-analysis/actions/workflows/check-data.yml)

Final project for the Machine Learning course (PAM), Federal University of Paraíba (UFPB), 2026.2.

We study how the lives of women in Afghanistan changed before and after the Taliban returned to power in August 2021, using three household surveys (MICS4 2010–11, AfDHS 2015 and MICS6 2022–23). Models trained on 2015 data are tested on 2022–23 data, and the drop in performance shows where women's situation changed the most.

## Documentation

- [docs/context.md](docs/context.md): full project context (research question, targets, datasets, data quality audit, methodology, timeline, ethics). **Read this first.**
- [docs/contexto_afghan-women-analysis_PT.pdf](docs/contexto_afghan-women-analysis_PT.pdf): Portuguese version of the context document.
- [data/README.md](data/README.md): who may access the data, inventory, key variables, harmonization pitfalls and checksums.
- [docs/references.md](docs/references.md): survey reports and DHS/MICS documentation.

## Data rules

The microdata is **not** in this repository and never will be (the DHS and MICS terms forbid redistribution).

- **Never commit data:** no `.zip`, `.dta`, `.sav`, `.csv` or other files with one row per person.
- **Never save notebook outputs:** tables like `df.head()` are microdata.
- **Publish only aggregated results**, at national or province level.
- **AfDHS 2015:** only the authorized team members (see [data/README.md](data/README.md#who-may-access-what)), through the restricted Drive folder.
- **MICS:** each person registers and downloads it with their own account.

A GitHub check ([`scripts/check_repo.py`](scripts/check_repo.py)) fails on every push that contains notebook outputs or data files. If the badge above turns red, tell the team at once.

## Getting started in Google Colab

### One-time setup

Use the Google account whose Drive holds the data (it may be different from your GitHub account).

1. **AfDHS 2015:** the folder **afghan-women-analysis DATA** must be in *My Drive*. If it shows under *Shared with me*, right-click it → *Organize → Add shortcut → My Drive*.
2. **MICS:** register at https://mics.unicef.org/country-profiles/afghanistan/3746, download `AFG_2022_MICS6_v01_M.zip` and `AFG_2010_MICS4_v01_M.zip`, and upload them to a folder of your own Drive named `afghan-women-mics`. Never put them in the shared folder.

### Browse the data

1. Open [`notebooks/00_browse_data_colab.ipynb` in Colab](https://colab.research.google.com/github/beapessoa/afghan-women-analysis/blob/main/notebooks/00_browse_data_colab.ipynb). Check, top right, that Colab is using the Google account with the data.
2. *Edit → Notebook settings*: make sure **Omit code cell output when saving this notebook** is ticked.
3. *Runtime → Run all*, then allow access to Google Drive: choose the same account as Colab and tick every permission box.
4. Check that step 2 prints `OK` for the three zips and step 4 ends with `All expected files are present.` If a zip is not at the expected path, the notebook searches your Drive for it; if it is still `MISSING`, fix its path in the form of step 1 and run again.
   - **If Drive does not connect** (for example *credential propagation was unsuccessful*, common with university accounts): in the form of step 1, set `SOURCE` to **Upload from my computer**, then run steps 1 and 2 again and pick the three zips from your computer.
5. When you finish: *Runtime → Disconnect and delete runtime*. This deletes the extracted data from Google's machine; your zips stay in Drive.

### Start a new analysis notebook

1. In Colab, *File → New notebook*.
2. **Before running anything**, *Edit → Notebook settings* → tick **Omit code cell output when saving this notebook**. New notebooks start with it off.
3. Paste this setup into the first cell (adjust the paths if your folders have other names):

   ```python
   from google.colab import drive
   drive.mount("/content/drive")

   DHS_ZIP = "/content/drive/MyDrive/afghan-women-analysis DATA/AF_2015_DHS_12022026_930_266989.zip"
   MICS6_ZIP = "/content/drive/MyDrive/afghan-women-mics/AFG_2022_MICS6_v01_M.zip"
   MICS4_ZIP = "/content/drive/MyDrive/afghan-women-mics/AFG_2010_MICS4_v01_M.zip"

   !git clone --quiet --depth 1 https://github.com/beapessoa/afghan-women-analysis.git /content/afghan-women-analysis
   %cd /content/afghan-women-analysis
   %pip install --quiet pyreadstat
   !python scripts/setup_data.py --dhs "$DHS_ZIP" --mics6 "$MICS6_ZIP" --mics4 "$MICS4_ZIP"
   ```

   If Drive does not connect, skip `drive.mount`: open the folder icon on the left (*Files*) → *Upload*, upload the three zips, and set the three paths to `/content/<file name>.zip`.

4. Then load the data in the next cells:

   ```python
   from src.harmonize import harmonize_all, ever_married_only, weighted_mean
   from src.load import load_dhs, load_mics6, load_mics4

   df = harmonize_all()                 # one row per woman, standardized columns
   comparable = ever_married_only(df)   # AfDHS 2015 only interviewed ever-married women
   ```

   The columns, their definitions and the pitfalls to keep in mind are in [`src/harmonize.py`](src/harmonize.py) and [data/README.md](data/README.md#harmonization-pitfalls).

### Save a notebook to this repository

1. Name it with a number and a topic, for example `01_audit_age_heaping.ipynb`.
2. Confirm that *Omit code cell output when saving* is still ticked.
3. *File → Save a copy in GitHub* → repository `beapessoa/afghan-women-analysis`, branch `main`, path `notebooks/01_audit_age_heaping.ipynb`, and a short commit message.
4. Open the repository's *Actions* tab (or look at the badge above) and check that "Check for microdata" is green.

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
