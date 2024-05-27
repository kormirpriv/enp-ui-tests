from pages.base_page import BasePage


class HomeTimesEditorPage(BasePage):

    def __init__(self, page):
        super().__init__(page)
        self.page.get_by_test_id("settings-icon_button").get_by_role("button").click()
        self.page.get_by_role("menuitem", name="Home Times Editor").click()
        self.number_of_hometimes_id = (
            '[class="MuiTablePagination-displayedRows css-qheky9"]'
        )
        self.hometimes_table_id = (
            '[class="custom-table ht-table MuiBox-root css-1k9ek97"]'
        )
        self.next_page_id = "home-times-table_next-page_button"

    def hundred_rows_per_page(self):
        return self.page.get_by_test_id("home-times-table_prev-page_button")

    def number_of_hometimes(self):
        return int(
            self.page.locator(self.number_of_hometimes_id).text_content().split()[2]
        )

    def list_of_hometimes(self):
        return self.page.locator("div[data-id]").all()

    def hometimes_table(self):
        return self.page.locator(self.hometimes_table_id)

    def next_page(self):
        return self.page.get_by_test_id(self.next_page_id)
