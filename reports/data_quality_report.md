# Data-quality report (M1)

Every number comes from our notebooks; the file is named in each section.

**Data:** LinkedIn Job Postings 2023-24, Kaggle version 13: `postings.csv` with 123,849 postings and 31 columns, plus 10 linked files.
**Our subset:** data and AI job titles -> 1,753 postings (579 with pay, 281 entry level). Filter and 50-title hand check (47 of 50 correct): `rija/rija_m1_joins_demand (3).ipynb`.

## 1. Missing values
Source: `quratulaain/Quratulain_m1_missing_duplicates (1).ipynb`, section 2.

| Column | % missing | Decision | Reason |
| --- | --- | --- | --- |
| `closed_time` | 99.1 | not used | almost every value is empty, so it tells us nothing |
| `skills_desc` | 98.0 | not used; skills come from `description` | almost always empty; the full description has the skills for every posting |
| `med_salary` | 94.9 | not used; we use `normalized_salary` | mostly empty; `normalized_salary` already turns every pay type into one yearly number   |
| `remote_allowed` | 87.7 | empty counted as "not remote" | the column only holds 1 (remote), so empty means the ad did not offer remote; this is an assumption |
| `applies` | 81.2 | not used | mostly empty, and the number of applications is not part of our questions |
| `min_salary`, `max_salary` | 75.9 | not used; we use `normalized_salary` | they are in different pay periods (hourly, monthly, yearly); `normalized_salary` puts all pay on one yearly scale |
| `normalized_salary`, `currency`, `pay_period` | 70.9 | the salary model uses only postings with pay | filling in missing pay would invent numbers, so only real pay is used |
| `formatted_experience_level` | 23.7 | filled with "Unknown" inside the model | dropping these rows would lose about a quarter of the data; "Unknown" keeps them as their own group |
| `description` | 0.0 (7 rows) | postings with an empty description dropped | skills come from the description, so a posting without one gives no skills |

## 2. Duplicates
Source: same notebook, section 4.
- Repeated `job_id`: 0. Fully identical rows: 0.
- Same title + company + description: 12,650 of 123,849 postings; 175 of our 1,753; 22 of the 574 pay rows.
- **Decision:** drop the repeats, keep the first one.
- **Reason:** the same ad posted again would count its skills and pay twice.

## 3. Inconsistent values
Source: same notebook, section 5.
- `work_type` and `formatted_work_type` hold the same 7 categories in two spellings. **Decision:** use `formatted_work_type` only. **Reason:** both columns hold the same information; formatted_work_type has the readable names (Full-time, Contract).
- Titles: 1,977 have spaces at the ends and 450 have double spaces; 72,521 different titles become 71,580 after lower-casing and trimming. **Decision:** the title filter lower-cases every title before matching. **Reason:** otherwise the same title written with different capitals or spaces would be missed by the filter.
- Locations: 13,365 have no comma (for example "United States"). **Decision:** locations are used only for the state chart; postings without a state code stay out of that chart. **Reason:** without a state code a posting can't be placed on the state chart; it is still used everywhere else.

## 4. Outliers in pay
Source: `ahtisham/ahtisham_m1_salary_quality.ipynb`, section 2 (first filter) and `ahtisham/ahtisham_m2_baseline.ipynb`, section 3 (final filter).
- Every posting with pay in our subset is in USD. Yearly pay (`normalized_salary`) ranged from 45 to 6,900,400 USD.
- The lowest values (45, 60, 63.5, 75) are marked yearly but look like hourly numbers; the highest (6,900,400) comes from an hourly post with a typo (65 to 6,570 per hour).
- **Decision:** keep yearly pay between 15,000 and 500,000 USD. With the final filter this removes 5 rows: 579 postings with pay -> 574. **Reason:** the 4 lowest are hourly pay marked as yearly and the highest is a typo, so all 5 are mistakes, not real pay. 15,000 is about one year of full-time work at the US minimum wage (7.25 x 2,080 hours = 15,080) .

## 5. Cleaning rules in our M2 and M3 notebooks
1. Data/AI title filter (Rija's final word lists) -> 1,753 postings.
2. Drop repeated postings (same title + company + description), keep the first -> 1,578.
3. Rules and clusters: drop postings with an empty description (none in our subset).
4. Salary model only: USD yearly pay between 15,000 and 500,000, repeats dropped (552 postings), then 3 equal bands of 184.

## 6. Hypothesis test
Source: `ahtisham/ahtisham_m1_salary_quality.ipynb`, section 3 (first filter, 578 postings with pay).
- Remote against not remote data/AI jobs: median 138,150 against 140,000 USD, Mann-Whitney p = 0.34. **What it means:** p is far above 0.05, so there is no clear pay difference: remote and non-remote data/AI jobs pay about the same.

## 7. EDA (first look at the data)
Sources: `quratulaain/Quratulain_m1_missing_duplicates (1).ipynb`, sections 5-6 (all postings); `rija/rija_m1_joins_demand (3).ipynb`, section 4 (data/AI subset); `ahtisham/ahtisham_m1_salary_quality.ipynb`, section 4 (pay, first filter, 578 postings with pay).
- Experience level, all 123,849 postings: Mid-Senior 41,489 · Entry 36,708 · empty 29,409 · Associate 9,826 · Director 3,746 · Internship 1,449 · Executive 1,222.
- Work type, all postings: Full-time 98,814 · Contract 12,117 · Part-time 9,696 · Temporary 1,190 · Internship 983 · Volunteer 562 · Other 487.
- Data/AI subset (1,753): Mid-Senior 759 · empty 528 · Entry 281 · Associate 98 · Director 43 · Internship 29 · Executive 15. 1,237 of the 1,753 have a US state code (used for the state chart). The role, industry and state charts are in the same notebook.
- Yearly pay, data/AI postings with pay (578): median 140,000 USD; the middle half is 110,000 to 178,100; range 35,000 to 500,000.
- Median pay by experience level: Internship 52,000 (7 postings) · Entry 114,938 (91) · Associate 98,750 (36) · Mid-Senior 145,000 (291) · Director 212,000 (21) · Executive 225,000 (7).
- Spearman correlation, all postings: views and applies 0.82; pay and views 0.13; pay and applies 0.13.
- **What it means:** 8 in 10 postings are full-time and Mid-Senior is the largest level, but about one in four postings has no experience level, so the model fills it with "Unknown". Pay mostly rises with level; only Associate (98,750) sits below Entry (114,938), and Internship and Executive have just 7 postings each. Ads with more views get more applications, but pay is only weakly linked to views and applies (0.13).
