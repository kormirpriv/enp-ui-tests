import time

import pytest
import random
from pages.fleet_page import *
from playwright.sync_api import Page, sync_playwright

HOST = "http://localhost:3000/"


@pytest.fixture(scope="function")
def browser():
    with sync_playwright() as p:
        browser = p.chromium.launch(headless=True)
        yield browser
        browser.close()


@pytest.fixture(scope="function")
def page(browser):
    page = browser.new_page()
    yield page
    page.close()


@pytest.mark.xdist_group(name="group1")
def test_items_on_list(page: Page):
    """
    TC-9285
    Given: Logged user in UI in Fleet view
    When: User click on truck from the list
    Than: Manifest list for given truck wil be shown
    And: Truck will be marked on the map
    """

    fleet = FleetPage(page)
    fleet.navigate()
    manifest_table = ManifestTable(page)

    truck_list_test_id = "truck-list-container"

    page.wait_for_selector(f'[data-testid="{truck_list_test_id}"]')
    page.wait_for_timeout(4000)
    trucks = fleet.fleet_list()
    truck_count = fleet.truck_count()
    assert len(trucks) > 0, "Number of trucks should be greater than 0."

    i = 0

    for truck in trucks:
        truck_id = truck.text_content()
        page.get_by_text(truck_id).first.wait_for(state="visible")
        page.get_by_text(truck_id).first.click()

        assert (
            manifest_table.manifest_table().is_visible()
        ), "Manifest table is not visible."
        assert (
                truck_id in fleet.truck_button_manifest().text_content()
        ), "Truck ID in manifest does not match the one selected from the list."
        assert fleet.truck_id_on_pin(
            truck_id
        ).is_visible(), "Pin with selected Truck is not visible on the map."

        i += 1

    assert (
            truck_count == i
    ), "Number of items on Fleet list does not match truck-list-count-label"


@pytest.mark.xdist_group(name="group2")
def test_run_assignment(page: Page):
    """
    TC - 10525
    Given: Logged user in UI in Fleet view
    When: User picks any carrier from filter "Carriers"
    And: From the given fleet choose a truck and use on it 'Run Assignments' for any time horizon
    Then: Run assignment works after applying filter
    """

    fleet = FleetPage(page)
    fleet.navigate()
    manifest_table = ManifestTable(page)
    run_assignment = RunAssignment(page)
    carriers = Carriers(page)

    carriers.carriers_button().click()
    carriers_list = carriers.carriers_list()

    for carrier in carriers_list:
        carrier.check()
        carriers.apply().click()

        truck = fleet.fleet_list()[0]
        truck.click()

        run_assignment.run_assignment().click()
        run_assignment.three_days().click()
        run_assignment.apply().click()

        page.wait_for_timeout(2000)

        assert not run_assignment.apply().is_visible()

        assert manifest_table.manifest_table().is_visible()

        possible_assignments = manifest_table.possible_assignment().count()

        if possible_assignments == 0:
            assert manifest_table.no_assignment().is_visible()
        else:
            assert not manifest_table.no_assignment().is_visible()

        fleet.truck_button_manifest().click()
        carriers.carriers_button().click()
        page.wait_for_timeout(2000)
        carrier.uncheck()


@pytest.mark.xdist_group(name="group3")
def test_pin_on_map(page: Page):
    """
    TC-9263
    Given: Logged user in UI in Fleet view
    When: User click on truck pin on the map
    Then: Two truck info details info should appear
    And: Map will be zoomed in for only selected truck

    TC-8726
    Given: Logged user in UI in Fleet view
    When: User click on truck pin on the map
    Then: Two truck info details info should appear
    And: Map will be zoomed in for only selected truck
    When: User clicks on close button
    Then: Popup window should be closed and not visible
    """

    fleet = FleetPage(page)
    fleet.navigate()
    truck_details = TruckDetails(page)
    fleet_popup = FleetPopupInfo(page)

    div_elements = fleet.list_of_truck_pins()

    start_range = 2
    end_range = len(div_elements)
    len_ = 20
    random_numbers = random.sample(range(start_range, end_range + 1), len_)

    for i in random_numbers:
        page.wait_for_timeout(1000)
        element_handle = fleet.pin(i)
        box = element_handle.bounding_box()

        center_x = box["x"] + box["width"] / 2
        center_y = box["y"] + box["height"] / 2

        page.mouse.click(408, 549)

        page.mouse.move(center_x, center_y)
        page.mouse.click(center_x, center_y)

        page.wait_for_timeout(3000)

        assert truck_details.truck_details_popup().is_visible()

        check_visibility(truck_details)
        check_visibility(fleet_popup)
        # TODO check if values in both popus are the same
        truck_details.close_button().click()
        assert not truck_details.truck_details_popup().is_visible()

        page.wait_for_timeout(2000)
        page.mouse.click(408, 549)


def check_visibility(popup):
    truck_without_driver = popup.person_off().is_visible

    if not truck_without_driver:
        assert (
            popup.status().is_visible()
        ), f"Status is not visible on {str(popup)} window."
        assert (
            popup.last_updated().is_visible()
        ), f"Last updated is not visible on {str(popup)} window."
        assert (
            popup.driver().is_visible()
        ), f"Driver id is not visible on {str(popup)} window."
        assert (
            popup.current_location().is_visible()
        ), f"Current Location is not visible on {str(popup)} window."
        assert (
            popup.revenue().is_visible()
        ), f"Revenue is not visible on {str(popup)} window."
        assert (
            popup.destination().is_visible()
        ), f"Destination is not visible on {str(popup)} window."
        assert popup.eta().is_visible(), f"ETA is not visible on {str(popup)} window."
        assert popup.pta().is_visible(), f"PTA is not visible on {str(popup)} window."

        assert (
            popup.eight_hour_clock().is_visible()
        ), f"8 hour clock is not visible on {str(popup)} window."
        assert (
            popup.eleven_hour_clock().is_visible()
        ), f"11 hour clock is not visible on {str(popup)} window."
        assert (
            popup.fourteen_hour_clock().is_visible()
        ), f"14 hour clock is not visible on {str(popup)} window."
        assert (
            popup.seventy_hour_clock().is_visible()
        ), f"70 hour clock is not visible on {str(popup)} window."

        assert popup.possible_assignment().is_visible(), (
            f"Possible assignment button is not visible on {str(popup)} window." ""
        )

    assert popup.truck().is_visible(), f"truck id on is not visible"

    assert popup.carrier().is_visible(), f"Carier is not visible on window"

    if str(popup) == "#truck-details-wrapper":
        assert (
            popup.minimize_button().is_visible()
        ), f"Minimize button on {str(popup)} window is not visible"
        assert (
            popup.close_button().is_visible()
        ), f"Close button on {str(popup)} window is not visible"
