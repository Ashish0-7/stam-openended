from typing import List

from pages.base_page import BasePage


class CartPage(BasePage):
    def get_page_title(self) -> str:
        return self.get_text("page_title")

    def get_cart_item_names(self) -> List[str]:
        return [el.text.strip() for el in self.find_all("cart_item_name")]

    def remove_product(self, product_name: str) -> None:
        self.click_element("remove_button_template", product_name=product_name)

    def proceed_to_checkout(self) -> None:
        self.click_element("checkout_button")
