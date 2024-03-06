from playwright.sync_api import Page


class BasePage:
    def __init__(self, page: Page):
        self.page = page

    def navigate(self):
        self.page.goto("http://localhost:3000/")
        self.page.wait_for_timeout(10000)
