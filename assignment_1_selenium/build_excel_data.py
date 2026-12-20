import argparse
from pathlib import Path

import openpyxl
from openpyxl.styles import Font, PatternFill

from utils.data_loader import load_config, load_test_cases_from_csv

PROJECT_ROOT = Path(__file__).resolve().parent


def build_excel_workbook() -> Path:
    config = load_config()
    csv_path = PROJECT_ROOT / config["data_source"]
    xlsx_path = PROJECT_ROOT / config["excel_source"]

    rows = load_test_cases_from_csv(csv_path)
    wb = openpyxl.Workbook()

    # Sheet 1: TestCases
    ws_cases = wb.active
    ws_cases.title = "TestCases"
    header_fill = PatternFill(start_color="0747A6", end_color="0747A6", fill_type="solid")
    header_font = Font(color="FFFFFF", bold=True)

    if rows:
        headers = list(rows[0].keys())
        ws_cases.append(headers)
        for col_idx in range(1, len(headers) + 1):
            cell = ws_cases.cell(row=1, column=col_idx)
            cell.fill = header_fill
            cell.font = header_font
        for row in rows:
            ws_cases.append([row[h] for h in headers])

        for col in ws_cases.columns:
            max_len = max(len(str(c.value or "")) for c in col)
            ws_cases.column_dimensions[col[0].column_letter].width = min(max_len + 4, 42)

    # Sheet 2: Config
    ws_cfg = wb.create_sheet("Config")
    ws_cfg.append(["key", "value"])
    for col_idx in (1, 2):
        cell = ws_cfg.cell(row=1, column=col_idx)
        cell.fill = header_fill
        cell.font = header_font
    for k, v in config.items():
        ws_cfg.append([str(k), str(v)])
    ws_cfg.column_dimensions["A"].width = 28
    ws_cfg.column_dimensions["B"].width = 44

    xlsx_path.parent.mkdir(parents=True, exist_ok=True)
    wb.save(xlsx_path)
    return xlsx_path


def main():
    parser = argparse.ArgumentParser(description="Build synchronized Excel test data workbook.")
    parser.parse_args()
    out = build_excel_workbook()
    print(f"Generated Excel workbook: {out}")


if __name__ == "__main__":
    main()
