# afghan-women-analysis

Final project for the Machine Learning course (PAM), Federal University of Paraíba (UFPB), 2026.2.

We study how the lives of women in Afghanistan changed before and after the Taliban returned to power in August 2021, using three household surveys (MICS4 2010–11, AfDHS 2015 and MICS6 2022–23). Models trained on 2015 data are tested on 2022–23 data, and the drop in performance shows where women's situation changed the most.

## Documentation

- [docs/context.md](docs/context.md): full project context (research question, targets, datasets, data quality audit, methodology, timeline, ethics).
- [docs/contexto_afghan-women-analysis_PT.pdf](docs/contexto_afghan-women-analysis_PT.pdf): Portuguese version of the context document.
- [docs/data.md](docs/data.md): where the data is, who may access it and how to set it up locally.

## Data

The microdata is **not** in this repository. It is in a restricted Google Drive folder, shared only with team members authorized by the DHS Program:

https://drive.google.com/drive/folders/1rlC46vTGBkrXiycUngaVDfC5LVIrSpu_

To get started:

1. Get access to the Drive folder (you must be authorized for the AfDHS 2015 data).
2. Download the datasets into `data/raw/afdhs_2015/`, `data/raw/mics6_2022_23/` and `data/raw/mics4_2010_11/`.
3. Read the rules in [docs/data.md](docs/data.md) before working with the files.

Key rules: never commit data to Git (`data/` is in `.gitignore`), never change the Drive sharing to "Anyone with the link", do not redistribute the files, and publish only aggregated, province-level results.
