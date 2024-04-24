from pages.base_page import BasePage


class TrackAndTracePage(BasePage):
    def __init__(self, page):
        super().__init__(page)
        self.items = 'tbody[class*="MuiTableBody-root row--truck"]'
        self.search_id = "search-input"

    def table(self):
        return self.locator(self.items).all()

    def trucks_number(self):
        return int(self.page.get_by_text("Trucks").text_content().split(" ")[0])

    def search(self):
        return self.page.get_by_test_id(self.search_id)
