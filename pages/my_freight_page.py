from pages.base_page import BasePage


class FreightPage(BasePage):

    def __init__(self, page):
        super().__init__(page)
        self.my_freight_id = "header_button_my-freight"
        self.all_filters_id = "header_button_all-filters"
        self.freight_pins_list_id = ".leaflet-pane.leaflet-marker-pane"
        self.manifest_count_id = "manifests-list_label_total-items-count"
        self.filtered_manifest_count_id = "manifests-list_label_filtered-items-count"
        self.view_manifest_list_id = "freight_side-panel_button_view-manifest-list"
        self.all_locations_button_id = "All Locations"
        self.locations_list_id = ".locations-select"
        self.locations_return_id = ".locations-label"
        self.close_freight_detail_id = ".drawer-action > .MuiButtonBase-root"

    def my_freight_button(self):
        return self.page.get_by_test_id(self.my_freight_id)

    def all_filters(self):
        return self.page.get_by_test_id(self.all_filters_id)

    def freight_pin_list(self):
        locator = self.page.locator(self.freight_pins_list_id)
        self.page.wait_for_timeout(3000)
        return locator.get_by_role(role="button").all()

    def manifest_count(self):
        return self.page.get_by_test_id(self.manifest_count_id).text_content()

    def filtered_manifest_count(self):
        return self.page.get_by_test_id(self.filtered_manifest_count_id).text_content()

    def view_manifest_list(self):
        return self.page.get_by_test_id(self.view_manifest_list_id)

    def all_locations_button(self):
        return self.page.get_by_text(self.all_locations_button_id)

    def locations_list(self):
        return self.page.locator(self.locations_list_id).locator("item").all()

    def locations_return(self):
        return self.page.locator(self.locations_return_id)

    def close_freight_detail(self):
        return self.page.locator(self.close_freight_detail_id)

    def assigned_loads(self):
        return self.page.get_by_role("button", name="A - Assigned")

    def completed_loads(self):
        return self.page.get_by_role("button", name="C - Completed")

    def dispatched_loads(self):
        return self.page.get_by_role("button", name="D - Dispatched")

    def pending_loads(self):
        return self.page.get_by_role("button", name="P - Pending")

    def unassigned_loads(self):
        return self.page.get_by_role("button", name="U - Unassigned")

    def cancelled_loads(self):
        return self.page.get_by_role("button", name="X - Cancelled")


class FreightAllFilters(BasePage):
    def __init__(self, page):
        super().__init__(page)
        self.location_filters_id = "freight-filters_accordion_location_expand"
        self.origin_city_id = "freight-filters_location_origin-city_expand"
        self.apply_id = "freight-filters_button_apply"
        self.origin_city_list_id = "freight-filters_location_origin-city-list"
        self.close_id = ".all-filters-container > button"
        self.manifest_section_id = "freight-filters_accordion_manifest_expand"
        self.manifest_status_id = "freight-filters_manifest_manifest-status_expand"
        self.reset_id = "freight-filters_button_reset"
        self.min_weight_id = "freight-filters_manifest_weight-range-count_min_input"
        self.max_weight_id = "freight-filters_manifest_weight-range-count_max_input"
        self.min_length_of_haul_id = (
            "freight-filters_manifest_length-of-haul-count_min_input"
        )
        self.max_length_of_haul_id = (
            "freight-filters_manifest_length-of-haul-count_max_input"
        )

    def origin_city(self):
        self.page.get_by_test_id(self.location_filters_id).click()
        self.page.wait_for_timeout(2000)
        return self.page.get_by_test_id(self.origin_city_id)

    def apply(self):
        return self.page.get_by_test_id(self.apply_id)

    def reset(self):
        return self.page.get_by_test_id(self.reset_id)

    def origin_city_list(self):
        return (
            self.page.get_by_test_id(self.origin_city_list_id)
            .locator(".MuiBox-root.css-0")
            .all()
        )

    def close_all_filters(self):
        return self.page.locator(self.close_id)

    def unselect_all(self):
        return self.page.get_by_role("button", name="Unselect All")

    def manifest_section(self):
        return self.page.get_by_test_id(self.manifest_section_id)

    def manifest_status(self):
        return self.page.get_by_test_id(self.manifest_status_id)

    def manifest_id(self):
        return self.page.get_by_role("combobox")

    def min_weight(self):
        return self.page.get_by_test_id(self.min_weight_id)

    def max_weight(self):
        return self.page.get_by_test_id(self.max_weight_id)

    def min_length_of_haul(self):
        return self.page.get_by_test_id(self.min_length_of_haul_id)

    def max_length_of_haul(self):
        return self.page.get_by_test_id(self.max_length_of_haul_id)


class LocationTab(FreightPage):

    def __init__(self, page):
        super().__init__(page)
        self.location_id = (
            '[class="MuiTypography-root MuiTypography-caption location css-f75aaf"]'
        )
        self.location_name_id = (
            '[class="MuiTypography-root MuiTypography-h5 name css-1c5cmaw"]'
        )
        self.coordinates_id = (
            '[class="MuiTypography-root MuiTypography-body1 gps css-199k6pb"]'
        )
        self.hours_of_operation_id = "div.event-container > div.location-details > div:nth-child(1) > div.property-value.bold"
        self.location_type_id = "div.event-container > div.location-details > div:nth-child(2) > div.property-value.bold"

    def location(self):
        return self.page.locator(self.location_id)

    def location_name(self):
        return self.page.locator(self.location_name_id)

    def coordinates(self):
        return self.page.locator(self.coordinates_id)

    def hours_of_operation(self):
        return self.page.locator(self.hours_of_operation_id)

    def location_type(self):
        return self.page.locator(self.location_type_id)
