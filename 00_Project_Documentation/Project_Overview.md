# Project Overview

## Title
**IPL Data Analytics – End-to-End Performance Analysis and Best Playing XI Selection**

## Background & Inspiration
This project adapts the end-to-end cricket analytics methodology taught in the [Codebasics T20 World Cup Data Analytics tutorial](https://www.youtube.com/watch?v=4QkYy1wANXA) to the **Indian Premier League (IPL) 2026 season (`74` matches, `17,527` deliveries)**.

Focusing on the complete **IPL 2026** tournament keeps the dataset crisp, verifiable, and aligned with the single-tournament scope of the Codebasics project while keeping the pipeline parameterized (`--season`) so additional seasons can be added cleanly later.

Rather than relying on static pre-cleaned Kaggle CSVs, this project starts directly from official ball-by-ball JSON match files from **Cricsheet**, engineers domain-accurate cricket statistics in **Python (Pandas & NumPy)**, enforces data integrity with **Pytest**, shapes an analytical **Star Schema** via **Power Query & DAX**, and delivers a **5-page interactive Power BI dashboard** culminating in a data-driven **Best IPL Playing XI**.

## Core Objectives
1. Build a reproducible, modular ETL pipeline from nested cricket JSON files to clean relational CSV tables.
2. Implement exact T20 cricket scorecard rules (legal deliveries, extras attribution, bowler-credited wickets, Super Over separation).
3. Validate data quality and statistical formulas programmatically using automated tests.
4. Create an intuitive, decision-ready Power BI report for franchise stakeholders.
5. Select and justify a balanced **Best IPL Playing XI** using multi-metric, role-based, threshold-filtered scoring.
6. Provide an optional **MySQL** analytical layer demonstrating SQL fluency (CTEs, joins, window functions).

## Tech Stack
- **Language & Libraries:** Python 3.12, Pandas, NumPy, Matplotlib, Seaborn, Requests
- **Notebooks & Testing:** Jupyter Notebook, Pytest
- **BI & Modeling:** Power Query (M), Power BI Desktop, DAX (Star Schema)
- **Optional SQL:** MySQL
- **Version Control:** Git & GitHub
