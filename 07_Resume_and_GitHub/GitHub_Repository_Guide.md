# GitHub Repository & Portfolio Publishing Guide

Use this guide to publish `IPL_Data_Analytics_Project` cleanly to GitHub so recruiters can immediately understand your workflow, run your code, and preview your Power BI dashboard.

---

## 1. Pre-Push Checklist
1. **Verify `.gitignore` is working:** Raw `.json` / `.zip` files in `01_Data/Raw/` are ignored so your repo stays fast and lightweight (anyone can re-download them via `download_data.py`).
2. **Add Power BI Dashboard Screenshots (Recommended!):**
   - Export or screenshot your 5 completed Power BI pages (`Page1_Overview.png` .. `Page5_Best_XI.png`) into `04_PowerBI/screenshots/` and embed 1–2 highlights in `README.md` so recruiters see your dashboard immediately without downloading `IPL_Analytics.pbix`.
3. **Run Tests Before Committing:**
   ```powershell
   python "02_Python_Analysis\scripts\validate_data.py"
   python -m pytest -v "06_Tests\test_data_validation.py"
   ```

---

## 2. Git Commands to Commit and Push

```powershell
# 1. Navigate inside the project folder
cd "IPL_Data_Analytics_Project"

# 2. Check tracked/untracked files (verify raw JSONs are NOT listed)
git status

# 3. Stage all project files
git add .

# 4. Create a clean, descriptive initial commit
git commit -m "Complete end-to-end IPL 2026 Data Analytics project (Python, Pytest, Power BI, MySQL)"

# 5. Create an empty repository on GitHub (e.g., ipl-2026-data-analytics-powerbi)
#    Then connect and push:
git branch -M main
git remote add origin https://github.com/<your-username>/ipl-2026-data-analytics-powerbi.git
git push -u origin main
```

---

## 3. Recommended GitHub Repository Metadata
- **Repository Name:** `ipl-2026-data-analytics-powerbi`
- **Short Description (About box):**
  > End-to-end IPL 2026 Cricket Data Analytics project using Python, Pandas, Pytest, Power Query, DAX Star Schema, 5-Page Power BI Dashboard, and MySQL—culminating in a data-driven Best Playing XI.
- **GitHub Topics (Tags):**
  `data-analytics` `python` `pandas` `power-bi` `dax` `power-query` `star-schema` `pytest` `mysql` `cricket-analytics` `ipl` `portfolio-project`
