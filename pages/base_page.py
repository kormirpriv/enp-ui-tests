from playwright.sync_api import Page


class BasePage(Page):
    def __init__(self, page: Page):
        super().__init__(page)
        self.page = page
        self.side_menu_id = '[class="sidebar--menu"]'

    def truck_and_trace(self):
        return self.page.get_by_role("button", name="Track & Trace")

    def fleet(self):
        return self.page.get_by_role("button", name="Fleet", exact=True)

    def freight(self):
        return self.page.get_by_role("button", name="Freight", exact=True)

    def external_freight(self):
        return self.page.get_by_role("button", name="External Freight")

    def side_menu_bar(self):
        return self.page.locator(self.side_menu_id)
