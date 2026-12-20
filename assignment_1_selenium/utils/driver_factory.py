from typing import Any, Dict

from selenium import webdriver
from selenium.webdriver.chrome.options import Options as ChromeOptions
from selenium.webdriver.edge.options import Options as EdgeOptions
from selenium.webdriver.firefox.options import Options as FirefoxOptions
from selenium.webdriver.remote.webdriver import WebDriver


def create_webdriver_session(config: Dict[str, Any]) -> WebDriver:
    """Create and configure a Selenium WebDriver session using external config settings."""
    browser = str(config.get("browser", "chrome")).lower()
    headless = bool(config.get("headless", True))
    width = int(config.get("window_width", 1400))
    height = int(config.get("window_height", 900))

    if browser == "chrome":
        options = ChromeOptions()
        if headless:
            options.add_argument("--headless=new")
        options.add_argument(f"--window-size={width},{height}")
        options.add_argument("--incognito")
        options.add_argument("--disable-gpu")
        options.add_argument("--no-sandbox")
        options.add_argument("--disable-dev-shm-usage")
        options.add_argument("--disable-notifications")
        options.add_argument("--disable-save-password-bubble")
        options.add_experimental_option(
            "prefs",
            {
                "credentials_enable_service": False,
                "profile.password_manager_enabled": False,
                "profile.password_manager_leak_detection": False,
            },
        )
        driver: WebDriver = webdriver.Chrome(options=options)
    elif browser == "edge":
        options = EdgeOptions()
        if headless:
            options.add_argument("--headless=new")
        options.add_argument(f"--window-size={width},{height}")
        options.add_argument("--inprivate")
        driver = webdriver.Edge(options=options)
    elif browser == "firefox":
        options = FirefoxOptions()
        if headless:
            options.add_argument("-headless")
        options.add_argument(f"--width={width}")
        options.add_argument(f"--height={height}")
        driver = webdriver.Firefox(options=options)
    else:
        raise ValueError(f"Unsupported browser specified in config: {browser}")

    implicit_wait = float(config.get("implicit_wait_sec", 0))
    page_load_timeout = float(config.get("page_load_timeout_sec", 30))
    if implicit_wait > 0:
        driver.implicitly_wait(implicit_wait)
    driver.set_page_load_timeout(page_load_timeout)
    return driver


def end_webdriver_session(driver: WebDriver) -> None:
    """Safely terminate the active WebDriver session."""
    if driver is not None:
        driver.quit()
