# Assignment 1 — Data-Driven E-Commerce Automation Testing Mini Project (CO5)

> **Course Outcome:** CO5 — Software Testing & Automation Mini Project  
> **Domain:** E-Commerce Web Application (`Swag Labs` — `https://www.saucedemo.com/`)  
> **Tool Stack:** Python 3.13, Selenium WebDriver 4.55.0, Pytest 9.2.0, pytest-html 4.2.0, OpenPyXL 3.1.5, Google Chrome (Headless / Headed configurable)  
> **Execution Date:** 2026-12-20  

---

## 1. Objective

Develop a modular, maintainable, **data-driven automation testing mini project** for an E-Commerce web application using **Selenium WebDriver**, strictly demonstrating all seven required aspects of WebDriver automation without hardcoding any input or data feed inside the source code.

---

## 2. Compliance with Required Aspects

| # | Required Aspect | How It Is Demonstrated | Implementation Location |
|---|---|---|---|
| 1 | **Create a WebDriver session** | Instantiates Chrome / Edge / Firefox dynamically using external `config.json` options (`headless`, window size, timeouts, password-bubble suppression). | [driver_factory.py](utils/driver_factory.py) |
| 2 | **Navigate to a Web page** | Opens the base URL loaded strictly from `data/config.json` via `driver.get(url)`. | [base_page.py](pages/base_page.py), [test_ecommerce_suite.py](tests/test_ecommerce_suite.py) |
| 3 | **Locate web elements** | Uses externalized `By.ID`, `By.CSS_SELECTOR`, and dynamic `By.XPATH` locator templates from `data/locators.json` with explicit `WebDriverWait` conditions. | [data_loader.py](utils/data_loader.py), [locators.json](data/locators.json) |
| 4 | **Perform actions on located elements** | Executes `clear()`, `send_keys()`, `click()`, `Select.select_by_value()`, menu navigation, add/remove cart actions, and form submissions. | `pages/*.py` Page Object classes |
| 5 | **Assert performed actions** | Verifies URL routes, page headings, error banners, sorted price/name lists, cart badge counts, cart contents, subtotal + tax = total arithmetic, and order confirmation header against expected values read from `data/test_cases.csv` / `data/test_data.xlsx`. | [test_ecommerce_suite.py](tests/test_ecommerce_suite.py) |
| 6 | **Report results of assertions** | Generates assertion-level **HTML Report** (with embedded screenshots), **Pytest-HTML Report**, **CSV Summary**, **JSON Structured Output**, and **Execution Log**. | [reporter.py](utils/reporter.py), `reports/*` |
| 7 | **End the session** | Always captures screenshot evidence and terminates the browser cleanly via `driver.quit()` inside a `finally` block. | [driver_factory.py](utils/driver_factory.py), [test_ecommerce_suite.py](tests/test_ecommerce_suite.py) |

---

## 3. Externalized Data Feeds (Zero Hardcoded Inputs)

All test inputs, URLs, credentials, product names, customer information, expected texts, timeouts, and element locators are stored externally and loaded at runtime:

- **[config.json](data/config.json)** — `base_url`, `browser`, `headless`, window dimensions, wait/load timeouts, screenshot toggle, file paths.
- **[locators.json](data/locators.json)** — Page-wise locator strategies (`id`, `css`, `xpath`) and parameterized XPath templates.
- **[test_cases.csv](data/test_cases.csv)** — 11 data-driven test scenarios including `username`, `password`, `products_to_add`, `products_to_remove`, `sort_option`, `first_name`, `last_name`, `email`, `mobile_no`, `postal_code`, `expected_url_fragment`, `expected_title`, `expected_message`, `expected_cart_count`.
- **[test_data.xlsx](data/test_data.xlsx)** — Synchronized Excel workbook with `TestCases` and `Config` sheets (`python run_tests.py --source excel` executes directly from Excel).

---

## 4. Test Architecture (Page Object Model)

```mermaid
flowchart LR
    DATA["External Data Feeds<br/>config.json / locators.json<br/>test_cases.csv / test_data.xlsx"] --> LOADER["utils/data_loader.py"]
    LOADER --> RUNNER["tests/test_ecommerce_suite.py<br/>& run_tests.py"]
    RUNNER --> FACTORY["utils/driver_factory.py<br/>Create / Quit WebDriver"]
    RUNNER --> POM["Page Object Model<br/>LoginPage / InventoryPage<br/>CartPage / CheckoutPage"]
    POM --> APP["Swag Labs E-Commerce<br/>Live Web Application"]
    RUNNER --> REP["utils/reporter.py<br/>Assertions & Evidence"]
    REP --> OUT["Reports & Screenshots<br/>test_report.html / pytest_report.html<br/>test_results.csv / json / log"]
```

---

## 5. Execution Summary

| Metric | Value |
|---|---|
| **Application Under Test** | Swag Labs E-Commerce Demo (`https://www.saucedemo.com/`) |
| **Browser** | Google Chrome (Headless mode via `config.json`) |
| **Run Window** | `2026-12-20 18:58:24` → `2026-12-20 18:59:25` |
| **Total Test Cases Executed** | **11** |
| **Passed** | **11** |
| **Failed** | **0** |
| **Pass Rate** | **100.0%** |
| **Total Assertions Verified** | **27 / 27 Passed** |
| **Total WebDriver Duration** | **35.19s** (pytest total: 62.03s incl. session overhead) |

---

## 6. Detailed Test Case Design & Execution Results

| Test ID | Module | Test Title | Key External Inputs (`test_cases.csv`) | Expected Verification | Assertions | Time | Status | Screenshot |
|---|---|---|---|---|---|---|---|---|
| **TC01** | Authentication | Valid User Login | `standard_user` / `<from_file>` | Redirects to `/inventory.html` with heading `Products` | 2/2 | 9.40s | **PASS** | [TC01_PASS.png](screenshots/TC01_PASS.png) |
| **TC02** | Authentication | Invalid Password Login | `standard_user` / `<wrong_from_file>` | Error banner contains `Username and password do not match`; stays on login page | 3/3 | 2.22s | **PASS** | [TC02_PASS.png](screenshots/TC02_PASS.png) |
| **TC03** | Authentication | Locked-Out User Login | `locked_out_user` / `<from_file>` | Error banner contains `Sorry, this user has been locked out.` | 3/3 | 2.22s | **PASS** | [TC03_PASS.png](screenshots/TC03_PASS.png) |
| **TC04** | Authentication | Empty Credentials Validation | blank credentials from file | Error banner contains `Username is required` | 3/3 | 2.04s | **PASS** | [TC04_PASS.png](screenshots/TC04_PASS.png) |
| **TC05** | Product Catalog | Sort Products by Price Low to High | `sort_option=lohi` | Prices sorted ascending: `[7.99, 9.99, 15.99, 15.99, 29.99, 49.99]` | 1/1 | 2.39s | **PASS** | [TC05_PASS.png](screenshots/TC05_PASS.png) |
| **TC06** | Product Catalog | Sort Products by Name Z to A | `sort_option=za` | Names sorted descending Z → A | 1/1 | 2.34s | **PASS** | [TC06_PASS.png](screenshots/TC06_PASS.png) |
| **TC07** | Shopping Cart | Add Multiple Products to Cart | `Sauce Labs Backpack \| Sauce Labs Bike Light` | Badge=`2`, URL=`/cart.html`, both products present | 4/4 | 2.52s | **PASS** | [TC07_PASS.png](screenshots/TC07_PASS.png) |
| **TC08** | Shopping Cart | Remove Product from Cart | Add 2, remove `Sauce Labs Backpack` | Badge=`1`, remaining=`['Sauce Labs Bolt T-Shirt']` | 2/2 | 2.72s | **PASS** | [TC08_PASS.png](screenshots/TC08_PASS.png) |
| **TC09** | Checkout | Checkout Validation Missing Postal Code | `Aarav Sharma`, `9876543210`, blank postal | Error contains `Postal Code is required`; remains on step one | 2/2 | 3.24s | **PASS** | [TC09_PASS.png](screenshots/TC09_PASS.png) |
| **TC10** | Checkout | End-to-End Checkout & Order Confirmation | `Backpack \| Fleece Jacket`, `Aarav Sharma`, `560001` | Badge=`2`, Total=`$86.38` (`subtotal + tax`), confirmation `Thank you for your order!` | 4/4 | 3.30s | **PASS** | [TC10_PASS.png](screenshots/TC10_PASS.png) |
| **TC11** | Authentication | User Logout and Session End | `standard_user` | Redirected to login page; login button visible | 2/2 | 2.80s | **PASS** | [TC11_PASS.png](screenshots/TC11_PASS.png) |

---

## 7. Generated Reports & Artifacts

- **Rich Custom HTML Report (with screenshots & assertion tables):** [test_report.html](reports/test_report.html)
- **Standard Pytest HTML Report:** [pytest_report.html](reports/pytest_report.html)
- **CSV Execution Summary:** [test_results.csv](reports/test_results.csv)
- **JSON Structured Results:** [test_results.json](reports/test_results.json)
- **Detailed Step-by-Step WebDriver Log:** [execution.log](reports/execution.log)

---

## 8. How to Re-Run

```powershell
cd "c:\stam openended\assignment_1_selenium"
pip install -r requirements.txt

# Option A: Run with Pytest + HTML Report (reads data/test_cases.csv)
pytest tests/test_ecommerce_suite.py -v --html=reports/pytest_report.html --self-contained-html

# Option B: Run standalone CLI directly from CSV or Excel
python run_tests.py --source csv
python run_tests.py --source excel
```

To run with a **visible browser window** or switch to **Edge/Firefox**, change `"headless": false` or `"browser": "edge"` in `data/config.json` — no code edits required.

---

## 9. Conclusion

The mini project successfully demonstrates a complete, production-style Selenium WebDriver automation framework using the **Page Object Model** and **strictly externalized data feeds** (`JSON`, `CSV`, and `XLSX`). All 11 functional, negative, boundary, sorting, cart, checkout, and logout test cases passed with **27/27 verified assertions**, full screenshot evidence, and reproducible HTML/CSV/JSON reports.
