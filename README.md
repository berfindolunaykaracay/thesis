# thesis

MSc thesis and JMS manuscript: regime-aware analysis of polymer/clay (MMT) nanocomposites.
The AI follow-up paper lives in a separate project, `~/Desktop/PNC-OOD-AI`.

## Folder map
| Path | Contents |
|---|---|
| `Dataset_LatestVersion_cleaned_v07.xlsx` | **Current dataset (v0.11, 704 records)**, used by all current scripts. The name is historical. Keep it at the root. |
| `Dataset_LatestVersion.xlsx` | Original uncleaned dataset. It is read by `data_cleaning/` and phase3. Keep it at the root. |
| `DATASET 1.xlsx` | Older dataset, read only by the legacy `scripts/manuscript_helpers/update_c4_scatter.py`. |
| `data_cleaning/` | Cleaning pipeline (`clean_dataset_v07.py`), checks (`verify_v07.py`, `duplicate_check.py`), manuscript numbers, and `manuscript_tools/` (docx redline scripts). |
| `phase1/` `phase2/` `phase3/` | Thesis analyses: C1–C4 stiffness clustering, integrated property layers, knowledge graph and embeddings. |
| `manuscript_figures/` | JMS manuscript figures and the script that makes them. |
| `thesis_final/` | Final thesis chapters (Markdown). |
| `thesis/` | Old drafts (superseded by `thesis_final/`). |
| `defense_presentation/` | Defense deck. |
| `UBMK2026/` | UBMK 2026 conference material. |
| `index.html`, `v07/`, `lib/` | GitHub Pages site (served from `main`). Do not move these. |
| `archive_previous/` | Early exploratory scripts. They are linked from `index.html`, so keep them in place. |
| `GraphReasoning/`, `setup.py` | Vendored Buehler GraphReasoning package. |
| `scripts/manuscript_helpers/` | One-off helpers (abbreviation table, JMS references, graph label/scatter fixes). Run them from the repository root. |
| `backups/dataset_versions/` | Earlier dataset snapshots (before arcsinh, NaN, PMA fix, row 183, v0.11). |
