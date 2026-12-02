# AI Job-Market Skill Miner (P08)

Data Mining course project (DS-311), Fall 2026.

**Live app:** https://p08-skill-miner.streamlit.app

## Question
What skills do data and AI job postings ask for, how do they group into job families, and how do they relate to disclosed pay?

| Question | Owner | Method |
| --- | --- | --- |
| Which skills appear together, and which are most common? | Quratulain Afzal | Association rules (FP-Growth) |
| What job families exist? | Rija Faisal | Clustering (TF-IDF + k-means) |
| Can job details predict a disclosed salary band? | Ahtisham Ul Hassan (lead) | Classification (logistic regression, decision tree, random forest) |

## Data
LinkedIn Job Postings (2023 - 2024) by Arsh Koneru on Kaggle, **version 13**, license **CC BY-SA 4.0**:
https://www.kaggle.com/datasets/arshkon/linkedin-job-postings

123,849 postings, 31 columns in `postings.csv`, plus 10 related files. Source details, file list and the quick files are in [`DATA_MANIFEST.md`](DATA_MANIFEST.md). Column meanings are in [`reports/data_dictionary.md`](reports/data_dictionary.md).

📁 **Team Google Drive workspace:** [Access Google Drive Folder](https://drive.google.com/drive/folders/181-Vo21XPKPlllpRPqDeAvGqK6fnKV3Y?usp=share_link)

## How to start
1. In Google Drive, open "Shared with me", right-click the team folder, and choose Organize → Add shortcut → My Drive (once per person).
2. [Open the loader in Colab](https://colab.research.google.com/github/AHTISHAM327/ai-job-market-skill-miner/blob/main/ahtisham/ahtisham_00_load_drive.ipynb) and choose Runtime → Run all. It loads the pinned version 13 from the team Drive copy and prints the first checks.

`notebooks/01_data_start.ipynb` is only the Kaggle backup. It downloads version 13 again from Kaggle and needs a Kaggle key in Colab Secrets. Use it only if the Drive copy is damaged.

## Run the app on your computer
```
pip install -r requirements.txt
streamlit run app/app.py
```
The app reads only the small result tables in `app/data/`, copied from our notebook outputs.

## Rules
- No raw data, processed data, passwords or Kaggle keys in this repo. Data lives in the shared Drive (`data/raw`, `data/processed`).
- Raw data is never edited; cleaned data is saved as a new numbered version (v001, v002, ...).
- Everyone works from the version marked current in `DATA_MANIFEST.md` (now v001).

## Structure
```
ai-job-market-skill-miner/
├── .streamlit/
│   └── config.toml                         # Streamlit theme and settings
├── ahtisham/                               # Ahtisham: classification (salary bands)
│   ├── ahtisham_00_load_drive.ipynb        # data loader (start here)
│   ├── ahtisham_m1_salary_quality.ipynb
│   ├── ahtisham_m2_baseline.ipynb
│   ├── ahtisham_m3_skills_model.ipynb
│   └── ahtisham_m4_salary_eval.ipynb
├── quratulaain/                            # Quratulain: association rules (FP-Growth)
│   ├── Quratulain_m1_missing_duplicates.ipynb
│   ├── quratulain_m2_rules.ipynb
│   ├── quratulain_m4_v001_rules.ipynb
│   └── linkedin_job_postings_data_mining.md
├── rija/                                   # Rija: clustering (TF-IDF + k-means)
│   ├── rija_m1_joins_demand.ipynb
│   ├── rija002_m2_clusters.ipynb
│   ├── rija_m4_clusters_eval.ipynb
│   └── dataset_notes.md
├── app/                                    # Streamlit dashboard
│   ├── app.py
│   └── data/                               # small result tables used by the app
│       ├── skills_top_v0.csv
│       ├── rules_top_v0.csv
│       ├── skill_groups_v0.csv
│       ├── clusters_v0.csv
│       ├── cluster_k_sweep_v0.csv
│       ├── salary_bands_v0.csv
│       ├── salary_scores_v0.csv
│       ├── salary_scores_v1.csv
│       ├── salary_band_report_v0.csv
│       ├── salary_band_report_v1.csv
│       ├── salary_importance_v1.csv
│       └── salary_leakage_v1.csv
├── notebooks/
│   └── 01_data_start.ipynb                 # Kaggle backup loader
├── reports/
│   ├── P08_proposal.pdf
│   ├── data_quality_report.md              # cleaning rules in section 5, AI use in section 8
│   └── data_dictionary.md
├── data/                                   # layout only; data files blocked by .gitignore
│   ├── raw/
│   └── processed/
├── DATA_MANIFEST.md                        # source, file list, current data version
├── requirements.txt
├── .gitignore
└── README.md
```

## Evaluation (M4)
Each technique is compared with a simple baseline and checked for leakage: see the app's **Evaluation** tab and the M4 notebooks (`ahtisham/ahtisham_m4_salary_eval.ipynb`, `quratulaain/quratulain_m4_v001_rules.ipynb`, `rija/rija_m4_clusters_eval.ipynb`).

## Contribution log
| Member | Mining technique | Other work |
| --- | --- | --- |
| Ahtisham Ul Hassan (lead) | Classification: salary bands (M2 baseline, M3 model with skills and job families, M4 tuned evaluation with leakage checks) | M1 pay check and hypothesis test, data loader, app and its Evaluation tab, data-quality report, README |
| Quratulain Afzal | Association rules: FP-Growth (M2 rules; M4 shuffled baseline, minimum-support effect, stability) | M1 missing values, duplicates and inconsistent values; DATA_MANIFEST checks; v001 cleaned dataset |
| Rija Faisal | Clustering: TF-IDF + SVD + k-means, checked with hierarchical clustering (M2 groups; M4 groups on cleaned text with a random baseline) | M1 joins, data/AI title filter and demand charts; dataset notes; data dictionary and dataset-guide fix (Quratulain's tasks, done by Rija); v001 reload check |


## Dates
M0 proposal 14 Oct · M1 21 Oct · M2 28 Oct · M3 18 Nov · M4 evaluation + app 2 Dec · feature freeze 16 Dec · submission and vivas 21-23 Dec
