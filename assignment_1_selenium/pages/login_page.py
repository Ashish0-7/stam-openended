from pages.base_page import BasePage


class LoginPage(BasePage):
    def enter_credentials(self, username: str, password: str) -> None:
        self.type_text("username_input", username)
        self.type_text("password_input", password)

    def submit_login(self) -> None:
        self.click_element("login_button")

    def login(self, username: str, password: str) -> None:
        self.enter_credentials(username, password)
        self.submit_login()

    def get_error_message(self) -> str:
        return self.get_text("error_banner")

    def is_login_button_visible(self) -> bool:
        return self.is_visible("login_button")
