from typing import List

from selenium.webdriver.support import expected_conditions as EC

from pages.base_page import BasePage


class InventoryPage(BasePage):
    def get_page_title(self) -> str:
        return self.get_text("page_title")

    def select_sort_option(self, sort_value: str) -> None:
        self.select_by_value("sort_dropdown", sort_value)

    def get_product_names(self) -> List[str]:
        return [el.text.strip() for el in self.find_all("item_name")]

    def get_product_prices(self) -> List[float]:
        prices: List[float] = []
        for el in self.find_all("item_price"):
            cleaned = "".join(ch for ch in el.text if ch.isdigit() or ch == ".")
            prices.append(float(cleaned))
        return prices

    def add_product_to_cart(self, product_name: str) -> None:
        self.click_element("product_action_button_template", product_name=product_name)

    def get_cart_badge_count(self) -> int:
        elements = self.find_all("cart_badge")
        if not elements:
            return 0
        return int(elements[0].text.strip())

    def open_cart(self) -> None:
        self.click_element("cart_link")

    def logout(self) -> None:
        self.click_element("burger_menu_button")
        logout_el = self.wait.until(EC.element_to_be_clickable(self._by("logout_link")))
        logout_el.click()
