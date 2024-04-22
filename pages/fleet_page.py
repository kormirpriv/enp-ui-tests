from playwright.sync_api import Page

from pages.base_page import BasePage


# TODO scrrencast assertions of menu items (carriers, fleet type, filters, etc.)
class FleetPage(Page):

    def __init__(self, page):
        super().__init__(page)
        self.page = page
        self.layers_panel_fleet_button = None
        self.layers_panel_freight_button = None
        self.layers_panel_external_freight_button = None
        self.count_test_id = "truck-list-count-label"
        self.fleet_button_id = "header_button_fleet"
        self.fleet_list_id = "truck-list-container"
        self.truck_list_test_id = "truck-list-container"
        self.truck_test_id = "truck-name"
        self.count_test_id = "truck-list-count-label"
        self.driver_status_button = "header_button_driver-status"
        self.low_util_button = (
            "header_button_all-filters_truck-utilization_option_low-utilization"
        )
        self.medium_util_button = (
            "header_button_all-filters_truck-utilization_option_medium-utilization"
        )
        self.high_util_button = (
            "header_button_all-filters_truck-utilization_option_high-utilization"
        )
        self.all_filters_button = "header_button_all-filters"
        self.settings_button = "SettingsIcon"
        self.close_button_id = "header_button_close"
        self.truck_pins_list_id = "div.icon.truck-map-pin-icon.with-truck"
        self.leaflet_pane = '[class="leaflet-pane leaflet-marker-pane"]'
        self.legend_button_id = ".leaflet-control > .MuiButtonBase-root"
        self.legend_tab_id = '[class="css-0 MuiPopper-root"]'
        self.is_critical_button_id = "header_button_is-critical"
        self.loading_monit_id = '[class="loading MuiBox-root css-0"]'
        self.compare_button_id = '#truck-details-wrapper > div.MuiStack-root.css-fl5olt > div > button'
        self.side_menu_id = '[class="sidebar--menu"]'
        self.carriers_button_id = "header_button_carriers"

    def fleet_button(self):
        self.page.get_by_test_id(self.fleet_button_id)

    def fleet_list(self):
        element_ = self.page.get_by_test_id(self.truck_list_test_id)
        fleet_list = element_.locator(".title").all()
        return fleet_list

    def truck_count(self):
        count = self.page.get_by_test_id(self.count_test_id)
        return int(count.text_content())

    def truck_button_manifest(self):
        return self.page.get_by_role("button", name="Truck")

    def truck_id_on_pin(self, truck_id):
        return self.page.get_by_role("button", name=truck_id, exact=True)

    def list_of_truck_pins(self):
        self.page.wait_for_timeout(10000)
        return (
            self.page.locator(self.leaflet_pane).locator(self.truck_pins_list_id).all()
        )

    def pin(self, i):
        return self.page.locator(
            f".leaflet-pane.leaflet-marker-pane > div:nth-child({i})"
        )

    def layers_panel(self):
        return self.page.get_by_role("button", name="1", exact=True)

    def layer_panel_fleet(self):
        return self.page.get_by_test_id(self.layers_panel_fleet_button).get_by_role("checkbox")

    def layer_panel_freight(self):
        return self.page.get_by_test_id(self.layers_panel_freight_button).get_by_role("checkbox")

    def legend_button(self):
        return self.page.locator(self.legend_button_id)

    def legend_tab(self):
        return self.page.locator(
            '[class ="MuiPaper-root MuiPaper-elevation MuiPaper-rounded MuiPaper-elevation1 css-4hx2e1"]')

    def freight(self):
        return self.page.get_by_role("button", name="Freight", exact=True)

    def close_(self):
        return self.page.get_by_test_id(self.close_button_id)

    def is_critical(self):
        return self.page.get_by_test_id(self.is_critical_button_id)

    def loading_monit(self):
        return self.page.locator(self.loading_monit_id)

    def compare(self):
        return self.page.locator(self.compare_button_id)

    def accept_comparison(self):
        return self.page.get_by_role("button", name="Accept")

    def truck_data_comparison(self):
        return self.page.get_by_role("heading", name="Truck Data Comparison")

    def low_utilization_filter(self):
        return self.page.get_by_test_id(self.low_util_button)

    def medium_utilization_filter(self):
        return self.page.get_by_test_id(self.medium_util_button)

    def high_utilization_filter(self):
        return self.page.get_by_test_id(self.high_util_button)

    def side_menu_bar(self):
        return self.page.locator(self.side_menu_id)

    def all_filters(self):
        return self.page.get_by_test_id(self.all_filters_button)

    def fleet_layer(self):
        return self.page.get_by_role("button", name="Fleet", exact=True)

    def freight_layer(self):
        return self.page.get_by_role("button", name="Freight", exact=True)

    def external_freight(self):
        return self.page.get_by_role("button", name="External Freight", exact=True)

    def carrier(self):
        return self.page.get_by_test_id(self.carriers_button_id)

    def accept_comparison(self):
        return self.page.get_by_role("button", name="Accept")

    def truck_data_comparison(self):
        return self.page.get_by_role("heading", name="Truck Data Comparison")

    def low_utilization_filter(self):
        return self.page.get_by_test_id(self.low_util_button)

    def medium_utilization_filter(self):
        return self.page.get_by_test_id(self.medium_util_button)

    def high_utilization_filter(self):
        return self.page.get_by_test_id(self.high_util_button)

    def side_menu_bar(self):
        return self.page.locator(self.side_menu_id)

    def all_filters(self):
        return self.page.get_by_test_id(self.all_filters_button)

    def fleet_layer(self):
        return self.page.get_by_role("button", name="Fleet", exact=True)

    def freight_layer(self):
        return self.page.get_by_role("button", name="Freight", exact=True)

    def external_freight(self):
        return self.page.get_by_role("button", name="External Freight", exact=True)


class AssignmentTable(FleetPage):

    def __init__(self, page):
        super().__init__(page)
        self.assignment_table_id = "truck-manifest-table"
        self.possible_assignment_id = "assignment-possible"
        self.no_assignment_id = "manifest-list-modal_label_no-assignments"
        self.actual_assignment_id = "assignment-actual"
        self.current_assignment_id = "assignment-current"

    def assignment_table(self):
        self.page.wait_for_selector(f'[data-testid="{self.assignment_table_id}"]')
        return self.page.get_by_test_id(self.assignment_table_id)

    def possible_assignment(self):
        return self.page.get_by_test_id(self.possible_assignment_id)

    def no_assignment(self):
        return self.page.get_by_test_id(self.no_assignment_id)

    def actual_assignment(self):
        return self.page.get_by_test_id(self.actual_assignment_id)

    def current_assignment(self):
        return self.page.get_by_test_id(self.current_assignment_id)


class ManifestTable(BasePage):
    def __init__(self, page):
        super().__init__(page)
        self.manifest_status_id = "manifest-table_cell_status"
        self.manifest_id = "manifest-table_cell_manifest-id"
        self.length_of_haul_id = "manifest-table_cell_length-of-haul"
        self.weight_id = "manifest-table_cell_weight"
        self.critical_label = "Mark as Critical Load"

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


class RunAssignment(FleetPage):

    def __init__(self, page):
        super().__init__(page)
        self.run_assignment_button = "header_button_run-assignments"
        self.three_days_id = "header_button_run-assignments_next-day-3"
        self.apply_button = "header_button_run-assignments_button_apply"

    def run_assignment(self):
        return self.page.get_by_test_id(self.run_assignment_button)

    def three_days(self):
        self.page.get_by_role("tab", name="Selected Truck").click()
        return self.page.get_by_text("Next 3 Days")

    def apply(self):
        return self.page.get_by_role("button", name="Apply")


class Carriers(FleetPage):

    def __init__(self, page):
        super().__init__(page)
        self.carriers_button_id = "header_button_carriers"
        self.carriers_locator = ".PrivateSwitchBase-input.css-1m9pwf3"

    def carriers_button(self):
        return self.page.get_by_test_id(self.carriers_button_id)

    def carriers_list(self):
        return self.page.locator(self.carriers_locator).all()

    def apply(self):
        return self.page.get_by_role("button", name="Apply")


class BasePopup(FleetPage):

    def __init__(self, page, popup_locator):
        super().__init__(page)
        self.popup_locator = popup_locator
        self.truck_details_popup_id = "#truck-details-wrapper"
        self.truck_id = "truck-details_label_truck-id"
        self.carrier_id = "truck-details_label_carrier"
        self.status_id = "truck-details_label_duty-status"
        self.last_updated_id = "truck-details_label_last-updated"
        self.driver_id = "truck-details_label_driver-id"
        self.current_location_id = "truck-details_label_current-location"
        self.revenue_id = "truck-details_label_revenue-miles-per-hour"
        self.destination_id = "truck-details_label_destination"
        self.eta_id = "truck-details_label_eta"
        self.pta_id = "truck-details_label_pta"
        self.eight_hour_clock_id = "truck-details_label_timer_8"
        self.eleven_hour_clock_id = "truck-details_label_timer_11"
        self.fourteen_hour_clock_id = "truck-details_label_timer_14"
        self.seventy_hour_clock_id = "truck-details_label_timer_70"
        self.possible_assignment_id = "truck-details_button_possible-assignment"
        self.person_off_id = "PersonOffIcon"

    def truck_details_popup(self):
        return self.popup_locator

    def truck(self):
        return self.popup_locator.get_by_test_id(self.truck_id)

    def carrier(self):
        return self.popup_locator.get_by_test_id(self.carrier_id)

    def status(self):
        return self.popup_locator.get_by_test_id(self.status_id)

    def last_updated(self):
        return self.popup_locator.get_by_test_id(self.last_updated_id)

    def driver(self):
        return self.popup_locator.get_by_test_id(self.driver_id)

    def current_location(self):
        return self.popup_locator.get_by_test_id(self.current_location_id)

    def revenue(self):
        return self.popup_locator.get_by_test_id(self.revenue_id)

    def destination(self):
        return self.popup_locator.get_by_test_id(self.driver_id)

    def eta(self):
        return self.popup_locator.get_by_test_id(self.eta_id)

    def pta(self):
        return self.popup_locator.get_by_test_id(self.pta_id)

    def eight_hour_clock(self):
        return self.popup_locator.get_by_test_id(self.eight_hour_clock_id)

    def eleven_hour_clock(self):
        return self.popup_locator.get_by_test_id(self.eleven_hour_clock_id)

    def fourteen_hour_clock(self):
        return self.popup_locator.get_by_test_id(self.fourteen_hour_clock_id)

    def seventy_hour_clock(self):
        return self.popup_locator.get_by_test_id(self.seventy_hour_clock_id)

    def person_off(self):
        return self.popup_locator.get_by_test_id(self.person_off_id)

    def possible_assignment(self):
        return self.popup_locator.get_by_test_id(self.possible_assignment_id)


class TruckDetails(BasePopup):

    def __init__(self, page):
        self.popup_locator = page.locator("#truck-details-wrapper")
        self.current_assignment_id = "current-assignment-button"
        self.minimize_icon_id = "MinimizeIcon"
        self.close_icon_id = "truck-details_button_close"
        super().__init__(page, popup_locator=self.popup_locator)

    def __str__(self):
        return "#truck-details-wrapper"

    def minimize_button(self):
        return self.popup_locator.get_by_test_id(self.minimize_icon_id)

    def close_button(self):
        return self.popup_locator.get_by_test_id(self.close_icon_id)

    def current_assignment(self):
        self.popup_locator.get_by_test_id(self.current_assignment_id)


class FleetPopupInfo(BasePopup):
    def __init__(self, page):
        self.popup_locator = page.locator(".fleet-popup-info")
        super().__init__(page, popup_locator=self.popup_locator)

    def __str__(self):
        return ".fleet-popup-info"

    def hide_actual_assignment(self):
        return self.popup_locator.get_by_role("button", name="Hide Actual Assignment")
