from playwright.sync_api import Page


class LoginPage:
    def __init__(self, page: Page):
        self.page = page
        self.email_placeholder = "Email Address"
        self.password_placeholder = "Password"

    def goto_(self, url):
        self.page.goto(url)

    def login(self, username, password):
        self.fill_username(username)
        self.page.wait_for_timeout(3000)
        self.fill_password(password)
        self.click_signin_button()
        self.page.wait_for_timeout(3000)

    def fill_username(self, username):
        self.page.get_by_placeholder(self.email_placeholder).click()
        self.page.get_by_placeholder(self.email_placeholder).fill(username)

    def fill_password(self, password):
        self.page.get_by_placeholder(self.password_placeholder).click()
        self.page.get_by_placeholder(self.password_placeholder).fill(password)

    def click_signin_button(self):
        self.page.get_by_role("button", name="Sign in").click()
