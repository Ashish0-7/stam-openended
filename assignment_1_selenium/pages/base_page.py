from pathlib import Path
from typing import Dict, List

from selenium.common.exceptions import TimeoutException
from selenium.webdriver.remote.webdriver import WebDriver
from selenium.webdriver.remote.webelement import WebElement
from selenium.webdriver.support import expected_conditions as EC
from selenium.webdriver.support.ui import Select, WebDriverWait

from utils.data_loader import resolve_locator


class BasePage:
    """Reusable Page Object base class encapsulating explicit waits and element actions."""

    def __init__(self, driver: WebDriver, page_locators: Dict[str, Dict[str, str]], timeout_sec: int):
        self.driver = driver
        self.locators = page_locators
        self.wait = WebDriverWait(driver, timeout_sec)

    def navigate_to(self, url: str) -> None:
        self.driver.get(url)

    def current_url(self) -> str:
        return self.driver.current_url

    def _by(self, locator_key: str, **format_kwargs: str):
        return resolve_locator(self.locators[locator_key], **format_kwargs)

    def find_visible(self, locator_key: str, **format_kwargs: str) -> WebElement:
        return self.wait.until(EC.visibility_of_element_located(self._by(locator_key, **format_kwargs)))

    def find_clickable(self, locator_key: str, **format_kwargs: str) -> WebElement:
        return self.wait.until(EC.element_to_be_clickable(self._by(locator_key, **format_kwargs)))

    def find_all(self, locator_key: str, **format_kwargs: str) -> List[WebElement]:
        return self.driver.find_elements(*self._by(locator_key, **format_kwargs))

    def type_text(self, locator_key: str, value: str) -> None:
        element = self.find_visible(locator_key)
        element.clear()
        if value:
            element.send_keys(value)

    def click_element(self, locator_key: str, **format_kwargs: str) -> None:
        element = self.find_clickable(locator_key, **format_kwargs)
        element.click()

    def get_text(self, locator_key: str, **format_kwargs: str) -> str:
        return self.find_visible(locator_key, **format_kwargs).text.strip()

    def is_visible(self, locator_key: str, **format_kwargs: str) -> bool:
        try:
            self.find_visible(locator_key, **format_kwargs)
            return True
        except TimeoutException:
            return False

    def select_by_value(self, locator_key: str, value: str) -> None:
        dropdown = Select(self.find_visible(locator_key))
        dropdown.select_by_value(value)

    def save_screenshot(self, output_path: Path) -> str:
        output_path.parent.mkdir(parents=True, exist_ok=True)
        self.driver.save_screenshot(str(output_path))
        return str(output_path)
