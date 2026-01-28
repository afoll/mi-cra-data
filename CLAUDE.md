# CLAUDE.md

This file provides guidance to Claude Code (claude.ai/code) when working with code in this repository.

## Project Overview

This is a Python data analysis project that automates the collection, extraction, and analysis of Michigan Cannabis Regulatory Agency (CRA) monthly reports. The goal is to build a time series dataset of plant destruction and harvest metrics and generate strategic insights for commercial cannabis cultivation sales teams.

## Project Structure

```
mi-cra-data/
├── michigan_cra_research_prompt.md   # Full project requirements/specification
├── cra_monthly_reports/              # Downloaded PDF reports (YYYY.MM CRA Report.pdf)
├── michigan_cra_plant_data.csv       # Extracted plant data time series
├── michigan_cra_analysis.ipynb       # Jupyter notebook with analysis and visualizations
└── extraction_log.txt                # Optional log of extraction issues
```

## Technical Stack

- **Language:** Python 3.x
- **PDF extraction:** `pdfplumber`, `PyMuPDF`, or `camelot-py`
- **Data/analysis:** `pandas`, `matplotlib`, `seaborn`
- **Web scraping:** `requests`, `beautifulsoup4`
- **Environment:** Jupyter Notebook

## Three Deliverables

1. **PDF Collection** — Download all CRA monthly reports from Jan 2022 to present into `./cra_monthly_reports/` using naming convention `YYYY.MM CRA Report.pdf`
2. **CSV Dataset** (`michigan_cra_plant_data.csv`) — Extract "Destroyed and Harvested Plants" table from each PDF. Columns: `year_month`, `immature_destroyed`, `vegetative_destroyed`, `flowering_destroyed`, `plants_harvested`
3. **Jupyter Notebook** (`michigan_cra_analysis.ipynb`) — Four sections: Data Overview, Harvest Trends, Destruction Analysis, Strategic Insights for Sales Leadership

## Key Conventions

- PDF naming: `YYYY.MM CRA Report.pdf` (alphabetical = chronological)
- CSV date format: `YYYY-MM`
- CSV sorted chronologically (oldest first)
- Rate-limit PDF downloads with delays between requests
- Log extraction failures rather than halting; continue processing remaining reports
- All visualizations must be publication-ready with proper labels, titles, and legends
- Strategic insights should be actionable and framed for a sales leadership audience, not just chart descriptions
