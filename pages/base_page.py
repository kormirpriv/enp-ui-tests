from playwright.sync_api import Page


class BasePage(Page):
    def __init__(self, page: Page):
        super().__init__(page)
        self.page = page
        self.side_menu_id = '[class="sidebar--menu"]'

    def track_and_trace(self):
        return self.page.get_by_role("button", name="Track & Trace")

    def fleet(self):
        return self.page.get_by_role("button", name="Fleet", exact=True)

    def freight(self):
        return self.page.get_by_role("button", name="Freight", exact=True)

    def external_freight(self):
        return self.page.get_by_role("button", name="External Freight")

    def side_menu_bar(self):
        return self.page.locator(self.side_menu_id)


class ManifestTable(BasePage):

    def __init__(self, page):
        super().__init__(page)
        self.manifest_status_id = "manifest-table_cell_status"
        self.manifest_id = "manifest-table_cell_manifest-id"
        self.length_of_haul_id = "manifest-table_cell_length-of-haul"
        self.weight_id = "manifest-table_cell_weight"
        self.critical_label = "Mark as Critical Load"
        self.rows_per_page_id = '[class="MuiSelect-select MuiTablePagination-select MuiSelect-standard MuiInputBase-input css-1cccqvr"]'

    def manifest_status_list(self):
        return self.page.get_by_test_id(self.manifest_status_id).all()

    def next_page(self):
        return self.page.get_by_label("Go to next page")

    def manifest_list(self):
        return self.page.get_by_test_id(self.manifest_id).locator(".mnfst").all()

    def length_of_haul_list(self):
        return self.page.get_by_test_id(self.length_of_haul_id).all()

    def weight_list(self):
        return self.page.get_by_test_id(self.weight_id).all()

    def critical(self):
        return self.page.get_by_label(self.critical_label)

    def rows_per_page(self):
        return self.page.locator(self.rows_per_page_id)

    def five_rows_per_page(self):
        return self.page.get_by_role("option", name="5")

    def ten_rows_per_page(self):
        return self.page.get_by_role("option", name="10")

    def twenty_five_rows_per_page(self):
        return self.page.get_by_role("option", name="25")

    def number_of_all_manifests(self):
        return int(
            self.page.locator('[class="MuiTablePagination-displayedRows css-qheky9"]')
            .text_content()
            .split(" ")[2]
        )
