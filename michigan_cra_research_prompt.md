# Michigan Cannabis Regulatory Agency (CRA) Monthly Report Analysis

## Project Overview

Automate the collection, extraction, and analysis of monthly reports published by Michigan's Cannabis Regulatory Agency. The goal is to build a time series dataset of plant destruction and harvest metrics, then generate actionable insights for commercial cannabis cultivation sales strategy.

**Source:** https://www.michigan.gov/cra/resources/cannabis-regulatory-agency-licensing-reports/cannabis-regulatory-agency-statistical-report

---

## Deliverables

### 1. PDF Report Collection
### 2. Structured CSV Dataset  
### 3. Analytical Jupyter Notebook

---

## Detailed Requirements

### Deliverable 1: Download and Organize Monthly Reports

**Objective:** Download all monthly CRA reports from January 2022 to present.

**Instructions:**
- Navigate to the CRA monthly reports page and identify all available PDF reports
- Download only reports dated January 2022 and later
- Save all PDFs to a new subfolder: `./cra_monthly_reports/`
- Use naming convention: `YYYY.MM CRA Report.pdf` (e.g., `2022.01 CRA Report.pdf`)
  - This ensures alphabetical sorting equals chronological sorting
- Log any months where reports are missing or unavailable

**Expected output:** A folder containing 30+ PDF files, chronologically named.

---

### Deliverable 2: Extract Plant Data to CSV

**Objective:** Parse the "Destroyed and Harvested Plants" table from each report and compile into a single flat file.

**Data Location:** Typically found in the second section of each report. Look for tables containing plant lifecycle stage breakdowns.

**Target Variables to Extract:**

| Column Name | Description |
|-------------|-------------|
| `year_month` | Format: `YYYY-MM` |
| `immature_destroyed` | Immature plants destroyed |
| `vegetative_destroyed` | Vegetative plants destroyed |
| `flowering_destroyed` | Flowering plants destroyed |
| `plants_harvested` | Total plants harvested |

**Instructions:**
- Use a PDF text extraction library (e.g., `pdfplumber`, `PyMuPDF`, or `camelot` for tables)
- Handle variations in table formatting across different report periods
- If a month's data cannot be extracted cleanly, log the issue and continue
- Validate extracted numbers are reasonable (non-negative integers)
- Sort final dataset chronologically (oldest first)

**Output:** `./michigan_cra_plant_data.csv`

**Example output format:**
```csv
year_month,immature_destroyed,vegetative_destroyed,flowering_destroyed,plants_harvested
2022-01,12500,8200,3100,145000
2022-02,11800,7900,2950,152000
...
```

---

### Deliverable 3: Analytical Jupyter Notebook

**Objective:** Create visualizations and analysis that would be valuable for the head of a commercial sales team at a Michigan cannabis cultivator.

**Output:** `./michigan_cra_analysis.ipynb`

**Required Content:**

#### Section A: Data Overview
- Time series line chart of all four metrics over time
- Summary statistics table (mean, std, min, max, latest value, YoY change)
- Data quality notes (any missing months, extraction issues)

#### Section B: Harvest Trends
- Monthly harvest volumes with trend line
- Year-over-year comparison (overlay multiple years on same month axis)
- Rolling 3-month and 12-month averages
- Seasonality analysis if patterns emerge

#### Section C: Destruction Analysis
- Stacked area chart showing destruction by plant stage over time
- Destruction rate metric: `(total_destroyed) / (total_destroyed + plants_harvested)`
- Stage-specific destruction rates over time

#### Section D: Strategic Insights for Sales Leadership

Think through what these metrics signal about the Michigan market and generate insights relevant to someone leading commercial sales for a cultivator. Consider:

- **Supply indicators:** What do harvest trends suggest about market supply? Are cultivators scaling up or pulling back?
- **Operational efficiency:** What might destruction rates reveal about industry-wide cultivation challenges? Are there seasonal patterns in crop loss?
- **Market timing:** Are there periods of historically lower harvests that might indicate supply constraints (and thus sales opportunities)?
- **Competitive dynamics:** What can we infer about how the broader market is behaving that would inform sales strategy?
- **Leading indicators:** Does destruction data lead or lag harvest data? Could destruction trends predict future supply shifts?

Generate 3-5 concrete, actionable insights with supporting visualizations. Frame each insight in terms of "what this means for our sales team."

---

## Technical Notes

- Use Python 3.x
- Recommended libraries: `requests`, `beautifulsoup4`, `pdfplumber` or `camelot-py`, `pandas`, `matplotlib`, `seaborn`
- Handle rate limiting politely if downloading many PDFs (add small delays between requests)
- Include error handling for network issues and malformed PDFs
- Add markdown documentation throughout the notebook explaining methodology and findings

---

## Project Structure

```
project_folder/
├── cra_monthly_reports/
│   ├── 2022.01 CRA Report.pdf
│   ├── 2022.02 CRA Report.pdf
│   └── ...
├── michigan_cra_plant_data.csv
├── michigan_cra_analysis.ipynb
└── extraction_log.txt  (optional: log any issues encountered)
```

---

## Success Criteria

1. All available monthly PDFs from 2022-present downloaded and correctly named
2. CSV contains complete time series with no duplicate rows
3. Notebook runs end-to-end without errors
4. Visualizations are clear, labeled, and publication-ready
5. Strategic insights section provides genuine analytical value, not just chart descriptions
