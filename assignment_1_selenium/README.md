# Assignment 1 — Data-Driven Selenium E-Commerce Automation

Automated testing suite for an E-Commerce web application using **Python + Selenium WebDriver + Pytest + Page Object Model** with **zero hardcoded test inputs**.

## Quick Start

```powershell
cd "c:\stam openended\assignment_1_selenium"
pip install -r requirements.txt

# Rebuild Excel workbook from CSV + config if you edit data/test_cases.csv
python build_excel_data.py

# Run via Pytest (generates both reports/pytest_report.html and reports/test_report.html)
pytest tests/test_ecommerce_suite.py -v --html=reports/pytest_report.html --self-contained-html

# Or run directly from CSV or Excel
python run_tests.py --source csv
python run_tests.py --source excel
```

## Key Files

- Documentation: [ASSIGNMENT_1_REPORT.md](ASSIGNMENT_1_REPORT.md)
- External Data Feeds: `data/config.json`, `data/locators.json`, `data/test_cases.csv`, `data/test_data.xlsx`
- Reports: `reports/test_report.html`, `reports/pytest_report.html`, `reports/test_results.csv`, `reports/test_results.json`, `reports/execution.log`
- Screenshots: `screenshots/TC01_PASS.png` through `screenshots/TC11_PASS.png`
