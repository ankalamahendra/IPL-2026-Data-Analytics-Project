# Project Workflow Architecture

This project follows a structured 10-phase end-to-end data analytics lifecycle aligned with the Codebasics Cricket Data Analytics workflow.

```
[1. Setup & Scoping]
        │
        ▼
[2. Cricsheet JSON Acquisition & Raw Inspection] ──► 01_Data/Raw/IPL_JSON/ (Untouched)
        │
        ▼
[3. JSON Flattening & Cleaning (Python/Pandas)]  ──► 01_Data/Interim/ & Processed/
        │
        ▼
[4. Feature Engineering & Pytest Validation]     ──► player_performance.csv, team_performance.csv
        │                                            06_Tests/test_data_validation.py
        ▼
[5. Exploratory Data Analysis (Matplotlib/Seaborn)] ► 05_Insights_and_Results/
        │
        ▼
[6. Power Query (M) Verification & Shaping]      ──► 04_PowerBI/Power_Query_Transformations.m
        │
        ▼
[7. Star Schema Modeling & DAX Measures]         ──► Fact & Dim tables + DAX_Measures.md
        │
        ▼
[8. 5-Page Power BI Dashboard]                   ──► 04_PowerBI/IPL_Analytics.pbix
        │
        ▼
[9. Data-Driven Best IPL Playing XI Selection]   ──► 05_Insights_and_Results/Best_IPL_Playing_XI_Analysis.md
        │
        ▼
[10. Optional SQL Layer, GitHub & Resume Prep]   ──► 03_SQL_Analysis/ & 07_Resume_and_GitHub/
```

## Phase Breakdown

| Phase | Focus Area | Primary Output(s) |
|---|---|---|
| **Phase 1** | Setup & Requirement Scoping | Folder structure, `Project_Requirement_Scoping.md`, `requirements.txt`, `.gitignore`, `PROJECT_PROGRESS.md` |
| **Phase 2** | Data Acquisition & Raw Inspection | `download_data.py`, raw Cricsheet JSON files, `Data_Source_and_Attribution.md` |
| **Phase 3** | JSON Processing & Data Cleaning | `process_json.py`, `clean_data.py`, `matches.csv`, `deliveries.csv`, `IPL_Data_Preprocessing.ipynb` |
| **Phase 4** | Feature Engineering & Validation | `feature_engineering.py`, `validate_data.py`, `test_data_validation.py`, `Data_Quality_Report.md`, `Metric_Definitions.md` |
| **Phase 5** | Exploratory Data Analysis | `IPL_Exploratory_Data_Analysis.ipynb`, domain insight summaries |
| **Phase 6** | Power Query Transformation | `Power_Query_Transformations.m` |
| **Phase 7** | Data Modeling & DAX | `Data_Model_Documentation.md`, `DAX_Measures.md` |
| **Phase 8** | Power BI Dashboard Development | `Dashboard_Design.md`, `IPL_Analytics.pbix` |
| **Phase 9** | Best IPL Playing XI Analysis | `player_roles.csv`, `Best_IPL_Playing_XI_Analysis.md` |
| **Phase 10** | Optional SQL, GitHub & Resume | `IPL_Analysis_Queries.sql`, `Resume_Project_Description.md`, `GitHub_Repository_Guide.md`, final `README.md` |
