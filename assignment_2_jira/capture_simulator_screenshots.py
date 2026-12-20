import time
from pathlib import Path

from selenium import webdriver
from selenium.webdriver.chrome.options import Options
from selenium.webdriver.common.by import By

ROOT = Path(__file__).resolve().parent
SIM_URL = (ROOT / "jira_simulator" / "index.html").resolve().as_uri()
SHOTS = ROOT / "screenshots"
SHOTS.mkdir(parents=True, exist_ok=True)


def main():
    opts = Options()
    opts.add_argument("--headless=new")
    opts.add_argument("--window-size=1480,920")
    opts.add_argument("--disable-gpu")
    driver = webdriver.Chrome(options=opts)
    try:
        driver.get(SIM_URL)
        time.sleep(0.8)

        # 1. Active Sprint Board
        driver.save_screenshot(str(SHOTS / "01_active_sprint_board.png"))

        # 2. Issue Detail Modal (Bug lifecycle example: SHOP-18)
        card = driver.find_element(By.CSS_SELECTOR, ".card[data-key='SHOP-18']")
        card.click()
        time.sleep(0.4)
        driver.save_screenshot(str(SHOTS / "02_issue_detail_bug_modal.png"))
        driver.find_element(By.ID, "mClose").click()
        time.sleep(0.2)

        # 3. Backlog & Epics
        driver.find_element(By.CSS_SELECTOR, ".nav-tab[data-view='backlog']").click()
        time.sleep(0.5)
        driver.save_screenshot(str(SHOTS / "03_backlog_and_epics.png"))

        # 4. Issues & JQL Query Navigator (filter bugs not done)
        driver.find_element(By.CSS_SELECTOR, ".nav-tab[data-view='jql']").click()
        time.sleep(0.4)
        driver.find_element(By.CSS_SELECTOR, ".chip[data-q='type = Bug']").click()
        time.sleep(0.4)
        driver.save_screenshot(str(SHOTS / "04_jql_bug_tracker.png"))

        # 5. Agile Reports & Dashboard
        driver.find_element(By.CSS_SELECTOR, ".nav-tab[data-view='reports']").click()
        time.sleep(0.6)
        driver.save_screenshot(str(SHOTS / "05_reports_dashboard.png"))

        print("Captured 5 Jira simulator screenshots in:", SHOTS)
    finally:
        driver.quit()


if __name__ == "__main__":
    main()
