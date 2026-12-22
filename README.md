# AI Marketing Agency for a Bank

A bank marketing agency run by seven AI employees. A trained Random Forest model scores customers, and AI employees (Manager, Data Analyst, Data Scientist, Strategist, Copywriter, Compliance Officer, Reporter) plan and write the campaign.

## Dataset
UCI Bank Marketing (bank-additional-full.csv), 41,188 rows, licence CC BY 4.0.
Source: https://archive.ics.uci.edu/dataset/222/bank+marketing

## Model results (20% unseen test data)
| Metric | Value |
|---|---|
| Accuracy | 0.848 |
| Precision | 0.403 |
| Recall | 0.62 |
| F1 | 0.488 |
| ROC-AUC | 0.8 |

## Folders
- `src/` pipeline, prediction, database, AI employees
- `app/` Streamlit web app (Admin and Analyst dashboards)
- `notebooks/` 01 to 06, run top to bottom
- `data/raw`, `data/processed`, `data/sample`
- `models/` trained model and metrics
- `tests/` pytest tests

## Quick start
See INSTALL.md. Windows: `setup.bat` then `run.bat`. macOS/Linux: `./setup.sh` then `./run.sh`.

## Roles
- admin: manage users, see all campaigns, model results
- analyst: create campaigns, single predictions, own history

## AI tool usage
AI assistance was used for planning and code support. All code was reviewed and understood by the author.