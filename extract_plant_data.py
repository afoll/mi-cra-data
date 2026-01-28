"""Extract Destroyed & Harvested Plants data from CRA monthly report PDFs."""

import os
import re
import csv
import pdfplumber

REPORTS_DIR = os.path.join(os.path.dirname(__file__), "cra_monthly_reports")
OUTPUT_CSV = os.path.join(os.path.dirname(__file__), "michigan_cra_plant_data.csv")
LOG_FILE = os.path.join(os.path.dirname(__file__), "extraction_log.txt")


def parse_number(val):
    """Parse a number string like '27,917' or '*N/A' into an int or None."""
    if val is None:
        return None
    val = val.strip()
    if not val or val.lower() in ("n/a", "*n/a", "-", ""):
        return None
    # Match a number with optional commas (e.g., "27,917" or "153153")
    match = re.match(r"^[\s*]*(\d[\d,]*)[\s]*$", val)
    if not match:
        return None
    return int(match.group(1).replace(",", ""))


def find_destroyed_harvested_tables(pdf):
    """Find all 'Destroyed & Harvested Plants' tables in a PDF.

    Returns a list of dicts with keys:
        immature_destroyed, vegetative_destroyed, flowering_destroyed, plants_harvested
    """
    results = []

    for page in pdf.pages:
        tables = page.extract_tables()
        for table in tables:
            if not table or len(table) < 4:
                continue

            # Check if this is a Destroyed & Harvested Plants table
            # The first row typically contains "Destroyed & Harvested Plants"
            first_row_text = " ".join(str(c) for c in table[0] if c)
            if "estroy" not in first_row_text and "arvest" not in first_row_text:
                continue

            # Parse the 4 data rows (rows 3-6 typically)
            data = {
                "immature_destroyed": None,
                "vegetative_destroyed": None,
                "flowering_destroyed": None,
                "plants_harvested": None,
            }

            for row in table:
                row_text = " ".join(str(c) for c in row if c).lower()
                # Find the numeric value in the row (usually the last non-None cell)
                num_val = None
                for cell in reversed(row):
                    if cell is not None:
                        parsed = parse_number(str(cell))
                        if parsed is not None:
                            num_val = parsed
                            break

                if "immature" in row_text and "destroy" in row_text:
                    data["immature_destroyed"] = num_val
                elif "vegetative" in row_text and "destroy" in row_text:
                    data["vegetative_destroyed"] = num_val
                elif "flowering" in row_text and "destroy" in row_text:
                    data["flowering_destroyed"] = num_val
                elif "harvest" in row_text and "plant" in row_text:
                    # Match "Plants Harvested" but not the table header
                    if num_val is not None:
                        data["plants_harvested"] = num_val

            # Only include if we got at least some data
            if any(v is not None for v in data.values()):
                results.append(data)

    return results


def sum_sections(sections):
    """Sum multiple sections (Medical + Adult-Use) into one row."""
    combined = {
        "immature_destroyed": 0,
        "vegetative_destroyed": 0,
        "flowering_destroyed": 0,
        "plants_harvested": 0,
    }
    for section in sections:
        for key in combined:
            if section[key] is not None:
                combined[key] += section[key]
    return combined


def extract_year_month_from_filename(filename):
    """Extract year_month from filename like '2022.01 CRA Report.pdf'."""
    match = re.match(r"(\d{4})\.(\d{2})", filename)
    if match:
        return f"{match.group(1)}-{match.group(2)}"
    return None


def main():
    pdf_files = sorted(
        f for f in os.listdir(REPORTS_DIR) if f.endswith(".pdf")
    )
    print(f"Found {len(pdf_files)} PDF files to process.\n")

    rows = []
    log_lines = []

    for filename in pdf_files:
        year_month = extract_year_month_from_filename(filename)
        if not year_month:
            msg = f"SKIP: Could not parse date from '{filename}'"
            print(msg)
            log_lines.append(msg)
            continue

        filepath = os.path.join(REPORTS_DIR, filename)
        try:
            with pdfplumber.open(filepath) as pdf:
                sections = find_destroyed_harvested_tables(pdf)

            if not sections:
                msg = f"WARN: No Destroyed & Harvested tables found in {filename}"
                print(msg)
                log_lines.append(msg)
                rows.append({
                    "year_month": year_month,
                    "immature_destroyed": "",
                    "vegetative_destroyed": "",
                    "flowering_destroyed": "",
                    "plants_harvested": "",
                })
                continue

            combined = sum_sections(sections)
            rows.append({
                "year_month": year_month,
                "immature_destroyed": combined["immature_destroyed"],
                "vegetative_destroyed": combined["vegetative_destroyed"],
                "flowering_destroyed": combined["flowering_destroyed"],
                "plants_harvested": combined["plants_harvested"],
            })

            msg = (
                f"OK ({len(sections)} section(s)): {filename} — "
                f"imm={combined['immature_destroyed']}, "
                f"veg={combined['vegetative_destroyed']}, "
                f"flw={combined['flowering_destroyed']}, "
                f"harv={combined['plants_harvested']}"
            )
            print(msg)
            log_lines.append(msg)

        except Exception as e:
            msg = f"ERROR: {filename} — {e}"
            print(msg)
            log_lines.append(msg)
            rows.append({
                "year_month": year_month,
                "immature_destroyed": "",
                "vegetative_destroyed": "",
                "flowering_destroyed": "",
                "plants_harvested": "",
            })

    # Sort chronologically
    rows.sort(key=lambda r: r["year_month"])

    # Write CSV
    fieldnames = [
        "year_month",
        "immature_destroyed",
        "vegetative_destroyed",
        "flowering_destroyed",
        "plants_harvested",
    ]
    with open(OUTPUT_CSV, "w", newline="", encoding="utf-8") as f:
        writer = csv.DictWriter(f, fieldnames=fieldnames)
        writer.writeheader()
        writer.writerows(rows)

    print(f"\nCSV written to {OUTPUT_CSV} ({len(rows)} rows)")

    # Append to extraction log
    with open(LOG_FILE, "a", encoding="utf-8") as f:
        f.write("\n\n--- Extraction Log ---\n")
        for line in log_lines:
            f.write(line + "\n")


if __name__ == "__main__":
    main()
