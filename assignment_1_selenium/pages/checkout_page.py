from pages.base_page import BasePage


class CheckoutPage(BasePage):
    @staticmethod
    def _extract_amount(raw_label: str) -> float:
        cleaned = "".join(ch for ch in raw_label if ch.isdigit() or ch == ".")
        return float(cleaned)

    def fill_customer_info(self, first_name: str, last_name: str, postal_code: str) -> None:
        self.type_text("first_name_input", first_name)
        self.type_text("last_name_input", last_name)
        self.type_text("postal_code_input", postal_code)

    def click_continue(self) -> None:
        self.click_element("continue_button")

    def get_error_message(self) -> str:
        return self.get_text("error_banner")

    def get_order_totals(self) -> tuple[float, float, float]:
        subtotal = self._extract_amount(self.get_text("summary_subtotal"))
        tax = self._extract_amount(self.get_text("summary_tax"))
        total = self._extract_amount(self.get_text("summary_total"))
        return subtotal, tax, total

    def click_finish(self) -> None:
        self.click_element("finish_button")

    def get_complete_header(self) -> str:
        return self.get_text("complete_header")

    def get_complete_text(self) -> str:
        return self.get_text("complete_text")
