import sys
import time
from pathlib import Path
from typing import Any, Dict, List

import pytest

PROJECT_ROOT = Path(__file__).resolve().parent.parent
if str(PROJECT_ROOT) not in sys.path:
    sys.path.insert(0, str(PROJECT_ROOT))

from pages.cart_page import CartPage
from pages.checkout_page import CheckoutPage
from pages.inventory_page import InventoryPage
from pages.login_page import LoginPage
from utils.data_loader import (
    load_config,
    load_locators,
    load_test_cases,
    split_pipe_values,
)
from utils.driver_factory import create_webdriver_session, end_webdriver_session
from utils.reporter import ExecutionReporter, TestExecutionRecord


def _build_input_summary(case: Dict[str, str]) -> str:
    parts: List[str] = []
    for key in (
        "username",
        "products_to_add",
        "products_to_remove",
        "sort_option",
        "first_name",
        "last_name",
        "email",
        "mobile_no",
        "postal_code",
    ):
        val = case.get(key, "")
        if val:
            parts.append(f"{key}={val}")
    if case.get("password"):
        parts.append("password=<from_file>")
    return ", ".join(parts) if parts else "blank_credentials_from_file"


def execute_single_case(
    case: Dict[str, str],
    config: Dict[str, Any],
    locators: Dict[str, Dict[str, Dict[str, str]]],
    reporter: ExecutionReporter,
) -> TestExecutionRecord:
    """Execute one data-driven test case demonstrating all 7 WebDriver lifecycle aspects."""
    timeout = int(config["explicit_wait_sec"])
    base_url = str(config["base_url"])
    screenshot_dir = PROJECT_ROOT / config["screenshot_dir"]

    record = TestExecutionRecord(
        test_id=case["test_id"],
        module=case["module"],
        test_title=case["test_title"],
        action_type=case["action_type"],
        input_summary=_build_input_summary(case),
    )

    driver = None
    start_ts = time.perf_counter()

    try:
        # 1. Create WebDriver session
        driver = create_webdriver_session(config)
        reporter.log_step(record, f"Created WebDriver session ({config['browser']}).")

        login_page = LoginPage(driver, locators["login"], timeout)
        inventory_page = InventoryPage(driver, locators["inventory"], timeout)
        cart_page = CartPage(driver, locators["cart"], timeout)
        checkout_page = CheckoutPage(driver, locators["checkout"], timeout)

        # 2. Navigate to target Web page (URL read from external config.json)
        login_page.navigate_to(base_url)
        reporter.log_step(record, f"Navigated to base URL from config: {base_url}")

        action_type = case["action_type"]
        username = case["username"]
        password = case["password"]
        expected_url = case["expected_url_fragment"]
        expected_title = case["expected_title"]
        expected_message = case["expected_message"]
        expected_cart_count = int(case["expected_cart_count"] or 0)
        products_to_add = split_pipe_values(case["products_to_add"])
        products_to_remove = split_pipe_values(case["products_to_remove"])

        # 3 & 4. Locate web elements & perform actions driven strictly by CSV/Excel row
        if action_type == "login_valid":
            login_page.login(username, password)
            reporter.log_step(record, f"Located login fields and submitted credentials for '{username}'.")

            current_url = inventory_page.current_url()
            actual_title = inventory_page.get_page_title()
            reporter.record_assertion(
                record, "URL contains expected post-login path", expected_url, current_url, expected_url in current_url
            )
            reporter.record_assertion(
                record, "Inventory page heading matches expected title", expected_title, actual_title, actual_title == expected_title
            )

        elif action_type == "login_invalid":
            login_page.login(username, password)
            reporter.log_step(record, "Submitted negative/validation login data from file.")

            actual_error = login_page.get_error_message()
            current_url = login_page.current_url()
            reporter.record_assertion(
                record,
                "Error banner displays expected message",
                expected_message,
                actual_error,
                expected_message.lower() in actual_error.lower(),
            )
            reporter.record_assertion(
                record,
                "User remains on login page",
                True,
                login_page.is_login_button_visible(),
                login_page.is_login_button_visible(),
            )
            reporter.record_assertion(
                record,
                "Current URL retains login route",
                expected_url,
                current_url,
                expected_url in current_url,
            )

        elif action_type == "sort_price_asc":
            login_page.login(username, password)
            reporter.log_step(record, f"Logged in as '{username}'.")
            inventory_page.select_sort_option(case["sort_option"])
            reporter.log_step(record, f"Selected sort option '{case['sort_option']}' from dropdown.")

            prices = inventory_page.get_product_prices()
            sorted_prices = sorted(prices)
            reporter.record_assertion(
                record,
                "Catalog prices are sorted in ascending order",
                sorted_prices,
                prices,
                prices == sorted_prices and len(prices) > 0,
            )

        elif action_type == "sort_name_desc":
            login_page.login(username, password)
            reporter.log_step(record, f"Logged in as '{username}'.")
            inventory_page.select_sort_option(case["sort_option"])
            reporter.log_step(record, f"Selected sort option '{case['sort_option']}' from dropdown.")

            names = inventory_page.get_product_names()
            sorted_names = sorted(names, reverse=True)
            reporter.record_assertion(
                record,
                "Catalog names are sorted in descending alphabetical order",
                sorted_names,
                names,
                names == sorted_names and len(names) > 0,
            )

        elif action_type == "add_to_cart":
            login_page.login(username, password)
            for prod in products_to_add:
                inventory_page.add_product_to_cart(prod)
                reporter.log_step(record, f"Added product from data file to cart: '{prod}'.")

            badge_count = inventory_page.get_cart_badge_count()
            reporter.record_assertion(
                record, "Cart badge count matches added items", expected_cart_count, badge_count, badge_count == expected_cart_count
            )

            inventory_page.open_cart()
            reporter.log_step(record, "Navigated to Shopping Cart page.")
            cart_items = cart_page.get_cart_item_names()
            reporter.record_assertion(
                record, "Cart page URL matches expected path", expected_url, cart_page.current_url(), expected_url in cart_page.current_url()
            )
            reporter.record_assertion(
                record, "Cart page title matches expected title", expected_title, cart_page.get_page_title(), cart_page.get_page_title() == expected_title
            )
            reporter.record_assertion(
                record,
                "All added products appear inside cart",
                sorted(products_to_add),
                sorted(cart_items),
                sorted(cart_items) == sorted(products_to_add),
            )

        elif action_type == "remove_from_cart":
            login_page.login(username, password)
            for prod in products_to_add:
                inventory_page.add_product_to_cart(prod)
            reporter.log_step(record, f"Added {len(products_to_add)} products from data file to cart.")

            inventory_page.open_cart()
            for prod in products_to_remove:
                cart_page.remove_product(prod)
                reporter.log_step(record, f"Removed product from cart: '{prod}'.")

            remaining_expected = [p for p in products_to_add if p not in products_to_remove]
            remaining_actual = cart_page.get_cart_item_names()
            badge_count = inventory_page.get_cart_badge_count()
            reporter.record_assertion(
                record, "Cart badge updated after removal", expected_cart_count, badge_count, badge_count == expected_cart_count
            )
            reporter.record_assertion(
                record,
                "Remaining cart items match expectation",
                sorted(remaining_expected),
                sorted(remaining_actual),
                sorted(remaining_actual) == sorted(remaining_expected),
            )

        elif action_type == "checkout_validation":
            login_page.login(username, password)
            for prod in products_to_add:
                inventory_page.add_product_to_cart(prod)
            inventory_page.open_cart()
            cart_page.proceed_to_checkout()
            checkout_page.fill_customer_info(case["first_name"], case["last_name"], case["postal_code"])
            checkout_page.click_continue()
            reporter.log_step(record, "Submitted checkout form with incomplete customer data from file.")

            actual_error = checkout_page.get_error_message()
            reporter.record_assertion(
                record,
                "Checkout validation error matches expected text",
                expected_message,
                actual_error,
                expected_message.lower() in actual_error.lower(),
            )
            reporter.record_assertion(
                record,
                "User remains on checkout step one",
                expected_url,
                checkout_page.current_url(),
                expected_url in checkout_page.current_url(),
            )

        elif action_type == "e2e_checkout":
            login_page.login(username, password)
            reporter.log_step(record, f"Logged in as '{username}'.")
            for prod in products_to_add:
                inventory_page.add_product_to_cart(prod)
            reporter.log_step(record, f"Added products to cart: {', '.join(products_to_add)}.")

            badge_count = inventory_page.get_cart_badge_count()
            reporter.record_assertion(
                record, "Cart badge count before checkout", expected_cart_count, badge_count, badge_count == expected_cart_count
            )

            inventory_page.open_cart()
            cart_page.proceed_to_checkout()
            checkout_page.fill_customer_info(case["first_name"], case["last_name"], case["postal_code"])
            reporter.log_step(
                record,
                f"Entered customer details from file (name={case['first_name']} {case['last_name']}, postal={case['postal_code']}, mobile={case['mobile_no']}).",
            )
            checkout_page.click_continue()

            subtotal, tax, total = checkout_page.get_order_totals()
            expected_total = round(subtotal + tax, 2)
            reporter.record_assertion(
                record,
                "Checkout overview total equals subtotal plus tax",
                expected_total,
                total,
                abs(total - expected_total) < 0.01,
            )

            checkout_page.click_finish()
            reporter.log_step(record, "Clicked Finish button to place order.")

            actual_header = checkout_page.get_complete_header()
            reporter.record_assertion(
                record,
                "Order confirmation URL matches expected path",
                expected_url,
                checkout_page.current_url(),
                expected_url in checkout_page.current_url(),
            )
            reporter.record_assertion(
                record,
                "Order confirmation header matches expected text",
                expected_message,
                actual_header,
                actual_header == expected_message,
            )

        elif action_type == "logout":
            login_page.login(username, password)
            reporter.log_step(record, f"Logged in as '{username}'.")
            inventory_page.logout()
            reporter.log_step(record, "Opened menu and clicked Logout link.")

            is_login_visible = login_page.is_login_button_visible()
            reporter.record_assertion(
                record, "Login button visible after logout", True, is_login_visible, is_login_visible
            )
            reporter.record_assertion(
                record, "URL redirected to login page", expected_url, login_page.current_url(), expected_url in login_page.current_url()
            )

        else:
            raise ValueError(f"Unsupported action_type in data file: {action_type}")

        record.status = "PASS"

    except Exception as exc:
        record.status = "FAIL"
        record.error_message = str(exc)
        raise
    finally:
        # Capture screenshot evidence before closing the session
        if driver is not None and config.get("capture_step_screenshots", True):
            shot_file = screenshot_dir / f"{record.test_id}_{record.status}.png"
            try:
                driver.save_screenshot(str(shot_file))
                record.screenshot_path = str(shot_file)
            except Exception:
                pass

        record.duration_sec = round(time.perf_counter() - start_ts, 2)
        reporter.add_record(record)

        # 7. End the WebDriver session
        if driver is not None:
            end_webdriver_session(driver)
            reporter.log_step(record, "Closed WebDriver session cleanly (driver.quit).")

    return record


CONFIG = load_config()
LOCATORS = load_locators(CONFIG)
TEST_CASES = load_test_cases(CONFIG, prefer_excel=False)


@pytest.fixture(scope="session")
def suite_reporter():
    reporter = ExecutionReporter(
        report_dir=PROJECT_ROOT / CONFIG["report_dir"],
        screenshot_dir=PROJECT_ROOT / CONFIG["screenshot_dir"],
        app_name=CONFIG["app_name"],
        base_url=CONFIG["base_url"],
        browser=CONFIG["browser"],
    )
    yield reporter
    reporter.export_all()


@pytest.mark.parametrize("test_case", TEST_CASES, ids=[c["test_id"] for c in TEST_CASES])
def test_ecommerce_data_driven(test_case: Dict[str, str], suite_reporter: ExecutionReporter):
    execute_single_case(test_case, CONFIG, LOCATORS, suite_reporter)
