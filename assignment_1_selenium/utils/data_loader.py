import csv
import json
from pathlib import Path
from typing import Any, Dict, List

import openpyxl
from selenium.webdriver.common.by import By

PROJECT_ROOT = Path(__file__).resolve().parent.parent
DEFAULT_CONFIG_PATH = PROJECT_ROOT / "data" / "config.json"

BY_STRATEGY_MAP = {
    "id": By.ID,
    "name": By.NAME,
    "css": By.CSS_SELECTOR,
    "xpath": By.XPATH,
    "class_name": By.CLASS_NAME,
    "tag_name": By.TAG_NAME,
    "link_text": By.LINK_TEXT,
    "partial_link_text": By.PARTIAL_LINK_TEXT,
}


def load_config(config_path: Path = DEFAULT_CONFIG_PATH) -> Dict[str, Any]:
    with open(config_path, "r", encoding="utf-8") as fh:
        return json.load(fh)


def load_locators(config: Dict[str, Any]) -> Dict[str, Dict[str, Dict[str, str]]]:
    locators_path = PROJECT_ROOT / config["locators_file"]
    with open(locators_path, "r", encoding="utf-8") as fh:
        return json.load(fh)


def resolve_locator(locator_spec: Dict[str, str], **format_kwargs: str):
    strategy_key = locator_spec["by"].lower()
    if strategy_key not in BY_STRATEGY_MAP:
        raise ValueError(f"Unsupported locator strategy: {strategy_key}")
    raw_value = locator_spec["value"]
    value = raw_value.format(**format_kwargs) if format_kwargs else raw_value
    return (BY_STRATEGY_MAP[strategy_key], value)


def _normalize_row(row: Dict[str, Any]) -> Dict[str, str]:
    normalized: Dict[str, str] = {}
    for key, val in row.items():
        if key is None:
            continue
        normalized[str(key).strip()] = "" if val is None else str(val).strip()
    return normalized


def load_test_cases_from_csv(csv_path: Path) -> List[Dict[str, str]]:
    with open(csv_path, "r", encoding="utf-8", newline="") as fh:
        reader = csv.DictReader(fh)
        return [_normalize_row(row) for row in reader]


def load_test_cases_from_excel(xlsx_path: Path, sheet_name: str = "TestCases") -> List[Dict[str, str]]:
    workbook = openpyxl.load_workbook(xlsx_path, data_only=True)
    sheet = workbook[sheet_name] if sheet_name in workbook.sheetnames else workbook.active
    rows = list(sheet.iter_rows(values_only=True))
    if not rows:
        return []
    headers = [str(cell).strip() if cell is not None else "" for cell in rows[0]]
    records: List[Dict[str, str]] = []
    for raw_row in rows[1:]:
        if all(cell is None or str(cell).strip() == "" for cell in raw_row):
            continue
        row_dict = {headers[idx]: raw_row[idx] for idx in range(len(headers)) if headers[idx]}
        records.append(_normalize_row(row_dict))
    return records


def load_test_cases(config: Dict[str, Any], prefer_excel: bool = False) -> List[Dict[str, str]]:
    if prefer_excel and config.get("excel_source"):
        excel_path = PROJECT_ROOT / config["excel_source"]
        if excel_path.exists():
            return load_test_cases_from_excel(excel_path)
    csv_path = PROJECT_ROOT / config["data_source"]
    return load_test_cases_from_csv(csv_path)


def split_pipe_values(raw_value: str) -> List[str]:
    if not raw_value:
        return []
    return [item.strip() for item in raw_value.split("|") if item.strip()]
