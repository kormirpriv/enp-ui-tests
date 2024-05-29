from playwright.sync_api import Page


class BasePage(Page):
    def __init__(self, page: Page):
        super().__init__(page)
        self.page = page
        self.side_menu_id = '[class="sidebar--menu"]'
        self.fleet_button_id = "main-menu_fleet_button"
        self.track_and_trace_button_id = "main-menu_track-and-trace_button"
        self.freight_button_id = "main-menu_freight_button"
        self.external_freight_id = "main-menu_external-freight_button"

    def track_and_trace(self):
        return self.page.get_by_test_id(self.track_and_trace_button_id)

    def fleet(self):
        return self.page.get_by_test_id(self.fleet_button_id)

    def freight(self):
        return self.page.get_by_test_id(self.freight_button_id)

    def external_freight(self):
        return self.page.get_by_test_id(self.external_freight_id)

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
