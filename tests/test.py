import pytest
import random
from pages.base_page import *
from pages.fleet_page import *
from pages.my_freight_page import *
from pages.login_page import *
from pages.track_and_trace import *
from pages.external_freight_page import *
from playwright.sync_api import Page, expect
import re
from PIL import Image
import io
import logging

LOGGER = logging.getLogger(__name__)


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
    manifest_table = AssignmentTable(page)

    truck_list_test_id = "truck-list-container"

    page.wait_for_selector(f'[data-testid="{truck_list_test_id}"]')
    page.wait_for_timeout(8000)
    trucks = fleet.fleet_list()
    assert len(trucks) > 0, "Number of trucks should be greater than 0."

    i = 0

    for truck in trucks:
        truck_id = truck.text_content()
        page.get_by_text(truck_id).first.wait_for(state="visible")
        page.get_by_text(truck_id).first.click()
        page.wait_for_timeout(5000)
        page.get_by_role("button", name=f"Truck {truck_id}").is_visible()

        assert (
            manifest_table.assignment_table().is_visible()
        ), "Manifest table is not visible."
        assert page.get_by_role(
            "button", name=f"Truck {truck_id}"
        ).is_visible(), (
            "Truck ID in manifest does not match the one selected from the list."
        )
        assert fleet.truck_id_on_pin(
            truck_id
        ).is_visible(), "Pin with selected Truck is not visible on the map."

        i += 1

    """assert (
            truck_count == i
    ), "Number of items on Fleet list does not match truck-list-count-label"""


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
    manifest_table = AssignmentTable(page)
    run_assignment = RunAssignment(page)
    carriers = Carriers(page)

    carriers.carriers_button().click()
    carriers_list = carriers.carriers_list()

    for carrier in carriers_list:
        carrier.check()
        carriers.apply().click()

        page.wait_for_timeout(10000)
        fleet_list = fleet.fleet_list()

        assert len(fleet_list) > 0, "Carrier has no trucks"

        truck = fleet_list[0]
        truck.click()

        run_assignment.run_assignment().click()
        run_assignment.three_days().click()
        page.wait_for_timeout(2000)
        run_assignment.apply().click()

        page.wait_for_timeout(20000)

        while fleet.loading_monit().is_visible():
            page.wait_for_timeout(30000)

        assert not page.get_by_text(
            "Request failed with status"
        ).is_visible(), "Run assignment ended up with error. "
        assert not run_assignment.apply().is_visible()

        assert manifest_table.assignment_table().is_visible()

        possible_assignments = manifest_table.possible_assignment().count()

        if possible_assignments == 0:
            assert manifest_table.no_assignment().is_visible()
        else:
            assert not manifest_table.no_assignment().is_visible()

        page.get_by_test_id("CloseIcon").click()
        page.get_by_test_id("header_button_fleet").click()
        carriers.carriers_button().click()
        page.wait_for_timeout(4000)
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
    truck_details = TruckDetails(page)
    fleet_popup = FleetPopupInfo(page)

    page.wait_for_timeout(3000)

    div_elements = fleet.list_of_truck_pins()

    start_range = 2
    end_range = len(div_elements)
    len_ = 5
    random_numbers = random.sample(range(start_range, end_range - 1), len_)
    page.get_by_test_id("CloseIcon").click()

    for i in random_numbers:
        element_handle = fleet.pin(i)
        page.wait_for_timeout(5000)
        box = element_handle.bounding_box()

        center_x = box["x"] + box["width"] / 2
        center_y = box["y"] + box["height"] / 2

        page.mouse.click(100, 600)

        page.mouse.move(center_x, center_y)
        page.mouse.click(center_x, center_y)
        page.mouse.move(100, 600)

        page.wait_for_timeout(4000)

        if not truck_details.truck_details_popup().is_visible():
            page.mouse.click(center_x, center_y)

        page.wait_for_timeout(4000)
        assert truck_details.truck_details_popup().is_visible()

        check_visibility(truck_details)
        check_visibility(fleet_popup)
        truck_details.close_button().click()
        assert not truck_details.truck_details_popup().is_visible()

        page.wait_for_timeout(2000)
        page.mouse.click(100, 600)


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


@pytest.mark.xdist_group(name="group1")
def test_freight_list_filtering(page: Page):
    """
    TC-7910
    Given: Logged user in UI in My Freight view
    When: User apply filter
    Then: Number or filtered manifests on lists will change
    """

    fleet = FleetPage(page)
    freight = FreightPage(page)
    all_filters = FreightAllFilters(page)

    fleet.freight().click()
    page.wait_for_timeout(15000)

    all_pins = freight.freight_pin_list()
    page.wait_for_timeout(4000)

    for i in range(5):
        page.wait_for_timeout(3000)
        freight.all_filters().click()

        all_filters.origin_city().click()

        origin_city_list = all_filters.origin_city_list()
        start_range = 2
        end_range = len(origin_city_list)
        page.wait_for_timeout(3000)

        random_number = random.randint(start_range, end_range - 1)
        page.wait_for_timeout(3000)
        city = origin_city_list[random_number]
        city.click()
        page.wait_for_timeout(2000)
        all_filters.apply().click()
        all_filters.close_all_filters()
        page.wait_for_timeout(3000)

        filtered_count = freight.filtered_manifest_count()
        total_count = freight.manifest_count()
        filtered_pins = freight.freight_pin_list()
        page.wait_for_timeout(4000)

        assert filtered_count != total_count
        assert len(filtered_pins) < len(all_pins)

        page.wait_for_timeout(3000)
        all_filters.unselect_all().click()

        all_filters.apply().click()
        all_filters.close_all_filters().click()


@pytest.mark.xdist_group(name="group2")
def test_filtering_by_status(page: Page):
    """
    TC - 13651
    Given: Logged user in UI in My Freight view
    When: User apply status filter
    Then: Only locations with given manifest status will appear
    """

    fleet = FleetPage(page)
    freight = FreightPage(page)
    all_filters = FreightAllFilters(page)
    manifest_table = ManifestTable(page)

    fleet.freight().click()

    page.wait_for_timeout(7000)
    freight.all_filters().click()
    page.wait_for_timeout(4000)

    all_filters.manifest_section().click()
    all_filters.manifest_status().click()
    statuses_list = [
        "A - Assigned",
        "C - Completed",
        "D - Dispatched",
        "P - Pending",
        "U - Unassigned",
    ]
    status = random.randint(0, len(statuses_list) - 1)
    page.wait_for_timeout(3000)
    page.get_by_label(statuses_list[status]).check()

    all_filters.apply().click()
    all_filters.close_all_filters().click()
    page.get_by_test_id("header_button_close").click()

    pins = freight.freight_pin_list()
    page.wait_for_timeout(5000)

    if len(pins) > 0:
        for i in range(1, len(pins)):
            page.wait_for_timeout(1000)
            element_handle = fleet.pin(i)
            box = element_handle.bounding_box()

            center_x = box["x"] + box["width"] / 2
            center_y = box["y"] + box["height"] / 2

            page.mouse.click(408, 549)

            page.mouse.move(center_x, center_y)
            page.mouse.click(center_x, center_y)

            page.wait_for_timeout(4000)

            if not page.locator(".sidebar").first.is_visible():
                page.mouse.click(center_x, center_y)

            if page.locator(".sidebar").first.is_visible():
                if not freight.view_manifest_list().is_visible():
                    freight.all_locations_button().click()
                    location_list = freight.locations_list()
                    for i in range(1, len(location_list)):

                        location_list[i].click()
                        freight.view_manifest_list().click()

                        statuses = manifest_table.manifest_status_list()

                        page.wait_for_timeout(2000)

                        for s in statuses:
                            assert (
                                statuses_list[status] in s.text_content()
                            ), f"Unccorect status - should be {statuses_list[status]} instead of {s.text_content()} "
                        freight.locations_return().click()

                else:
                    freight.view_manifest_list().click()

                    statuses = manifest_table.manifest_status_list()
                    page.wait_for_timeout(2000)

                    for s in statuses:
                        assert (
                            statuses_list[status] in s.text_content()
                        ), f"Unccorect status - should be {statuses_list[status]} instead of {s.text_content()} "

                freight.close_freight_detail().click()


@pytest.mark.xdist_group(name="group3")
def test_filtering_by_id(page: Page):
    """
    TC - 13652
    Given: Logged user in UI in My Freight view
    When: User specify some manifest id in All filters tab
    Then: Only locations with given manifest id will appear

    """

    fleet = FleetPage(page)
    freight = FreightPage(page)
    all_filters = FreightAllFilters(page)
    manifest_table = ManifestTable(page)

    fleet.freight().click()

    page.wait_for_timeout(4000)
    freight.all_filters().click()

    all_filters.reset().click()
    page.wait_for_timeout(3000)
    all_filters.manifest_section().click()

    all_filters.manifest_id().click()
    manifest_id_list = page.get_by_role("option").all()
    start_range = 2
    end_range = len(manifest_id_list)

    random_number = random.randint(start_range, end_range - 1)

    manifest = page.get_by_role("option").nth(random_number).text_content()
    page.get_by_role("option").nth(random_number).click()
    page.wait_for_timeout(3000)

    all_filters.apply().click()
    page.wait_for_timeout(3000)
    all_filters.close_all_filters().click()
    page.get_by_test_id("header_button_close").click()

    pins = freight.freight_pin_list()
    page.wait_for_timeout(5000)

    if len(pins) > 0:
        for i in range(1, len(pins)):
            page.wait_for_timeout(1000)
            element_handle = fleet.pin(i)
            box = element_handle.bounding_box()

            center_x = box["x"] + box["width"] / 2
            center_y = box["y"] + box["height"] / 2

            page.mouse.click(408, 549)

            page.mouse.move(center_x, center_y)
            page.mouse.click(center_x, center_y)

            page.wait_for_timeout(2000)

            if not page.locator(".sidebar").first.is_visible():
                page.mouse.click(center_x, center_y)

            if page.locator(".sidebar").first.is_visible():

                if not freight.view_manifest_list().is_visible():
                    freight.all_locations_button().click()
                    location_list = freight.locations_list()
                    for i in range(1, len(location_list)):

                        location_list[i].click()
                        freight.view_manifest_list().click()
                        page.wait_for_timeout(2000)
                        manifests = manifest_table.manifest_list()
                        page.wait_for_timeout(2000)

                        for s in manifests:
                            assert (
                                s.text_content() == manifest
                            ), f"Unccorect manifest id after filtering - should be {manifest} instead of {s.text_content()} "

                        freight.locations_return().click()

                else:
                    freight.view_manifest_list().click()
                    page.wait_for_timeout(2000)
                    manifests = manifest_table.manifest_list()
                    page.wait_for_timeout(2000)

                    for s in manifests:
                        assert (
                            s.text_content() == manifest
                        ), f"Unccorect manifest id after filtering - should be {manifest} instead of {s.text_content()} "

                freight.close_freight_detail().click()


@pytest.mark.xdist_group(name="group1")
def test_filtering_by_weight_length(page: Page):
    """
    TC - 13653
    Given: Logged user in UI in My Freight view
    When: User specify some length of haul and weight in All filters tab
    Then: Only locations with given weight and length will appear

    """

    fleet = FleetPage(page)
    freight = FreightPage(page)
    all_filters = FreightAllFilters(page)
    manifest_table = ManifestTable(page)

    fleet.freight().click()

    page.wait_for_timeout(10000)
    freight.all_filters().click()

    all_filters.manifest_section().click()

    all_filters.min_weight().click()
    all_filters.min_weight().fill("200 (lb)")

    all_filters.max_weight().click()
    all_filters.max_weight().fill("800 (lb)")

    all_filters.min_length_of_haul().click()
    all_filters.min_length_of_haul().fill("200 (mi)")
    all_filters.max_length_of_haul().click()
    all_filters.max_length_of_haul().fill("300 (mi)")

    page.wait_for_timeout(6000)

    all_filters.apply().click()
    all_filters.close_all_filters()
    page.get_by_test_id("header_button_close").click()

    all_filters.close_all_filters()

    pins = freight.freight_pin_list()
    page.wait_for_timeout(5000)

    if len(pins) > 0:
        for i in range(1, len(pins)):
            page.wait_for_timeout(1000)
            element_handle = fleet.pin(i)
            box = element_handle.bounding_box()

            center_x = box["x"] + box["width"] / 2
            center_y = box["y"] + box["height"] / 2

            page.mouse.click(408, 549)

            page.mouse.move(center_x, center_y)
            page.mouse.click(center_x, center_y)

            page.wait_for_timeout(3000)

            if not page.locator(".sidebar").first.is_visible():
                page.mouse.click(center_x, center_y)

            if page.locator(".sidebar").first.is_visible():

                if not freight.view_manifest_list().is_visible():
                    freight.all_locations_button().click()
                    location_list = freight.locations_list()
                    for i in range(1, len(location_list)):

                        location_list[i].click()
                        freight.view_manifest_list().click()
                        page.wait_for_timeout(2000)

                        len_of_haul = manifest_table.length_of_haul_list()
                        weight = manifest_table.weight_list()
                        page.wait_for_timeout(2000)

                        for s in len_of_haul:
                            matches = re.findall(r"\b\d+\b", s.text_content())
                            numeric_part = int(matches[0])
                            assert (
                                300 >= numeric_part >= 200
                            ), f"Unccorect length of haul after filtering - should be between 200 and 300 instead of {numeric_part} "
                        for s in weight:
                            matches = re.findall(r"\b\d+\b", s.text_content())
                            numeric_part = int(matches[0])
                            assert (
                                800 >= numeric_part >= 200
                            ), f"Unccorect weight after filtering - should be between 200 and 800 instead of {numeric_part} "

                        freight.locations_return().click()

                else:
                    freight.view_manifest_list().click()
                    page.wait_for_timeout(2000)

                    len_of_haul = manifest_table.length_of_haul_list()
                    weight = manifest_table.weight_list()

                    for s in len_of_haul:
                        matches = re.findall(r"\b\d+\b", s.text_content())
                        numeric_part = int(matches[0])
                        assert (
                            300 >= numeric_part >= 200
                        ), f"Unccorect length of haul after filtering - should be between 200 and 300 instead of {numeric_part} "
                    for s in weight:
                        matches = re.findall(r"\b\d+\b", s.text_content())
                        numeric_part = int(matches[0])
                        assert (
                            800 >= numeric_part >= 200
                        ), f"Unccorect weight after filtering - should be between 200 and 800 instead of {numeric_part} "

                freight.close_freight_detail().click()


@pytest.mark.xdist_group(name="group2")
def test_legend_icons(page, assert_snapshot):
    """
    TC - 13729
    Given: Logged user in UI in Fleet view
    When: User clicks on map legend icon
    Then: Map legend will appear

    """

    fleet = FleetPage(page)
    fleet.legend_button().click()

    page.mouse.move(1000, 400)

    for i in range(7):
        legend = fleet.legend_tab().screenshot()
        image = Image.open(io.BytesIO(legend))

        width, height = image.size
        left = 10
        top = 10
        right = width - 10
        bottom = height - 10
        cropped_image = image.crop((left, top, right, bottom))
        cropped_buffer = io.BytesIO()
        cropped_image.save(cropped_buffer, format="PNG")
        cropped_image_bytes = cropped_buffer.getvalue()
        assert_snapshot(cropped_image_bytes, f"legend_icons/legend_{i}.png")
        page.mouse.move(1000, 400)
        page.mouse.down()
        page.mouse.wheel(0, 350)
        page.wait_for_timeout(3000)


@pytest.mark.xdist_group(name="group2")
def test_actual_assignment(page):
    fleet = FleetPage(page)
    assignment_table = AssignmentTable(page)
    page.wait_for_timeout(8000)

    carriers = Carriers(page)
    carriers.carriers_button().click()
    carriers_list = carriers.carriers_list()

    for carrier in carriers_list:
        carrier.check()
        carriers.apply().click()
        page.wait_for_timeout(5000)

        if len(fleet.fleet_list()) > 0:

            if len(fleet.fleet_list()) < 4:
                count = len(fleet.fleet_list())
            else:
                count = 4

            for i in range(count):
                truck_id = fleet.fleet_list()[i].text_content()
                page.get_by_text(truck_id).first.wait_for(state="visible")
                page.get_by_text(truck_id).first.click()

                assignments = assignment_table.actual_assignment().all()

                assert (
                    len(assignments) <= 1
                ), f"Truck can only have at most one actual assignment, but found {len(assignments)}."

        fleet.truck_button_manifest().click()
        carriers.carriers_button().click()
        page.wait_for_timeout(2000)
        carrier.uncheck()


@pytest.mark.xdist_group(name="group2")
def test_show_critical(page):
    fleet = FleetPage(page)
    page.wait_for_timeout(8000)
    manifest_table = ManifestTable(page)
    page.wait_for_timeout(8000)

    page.get_by_test_id("assignment-actual")

    trucks = fleet.fleet_list()

    critical_truck_id = ""
    manifest = ""
    for truck in trucks:
        truck_id = truck.text_content()
        page.get_by_text(truck_id).first.wait_for(state="visible")
        page.get_by_text(truck_id).first.click()
        page.wait_for_timeout(3000)

        if (
            page.get_by_test_id("assignment-current").is_visible()
            and not page.get_by_test_id("assignment-current")
            .get_by_test_id("ErrorIcon")
            .is_visible()
        ):
            page.get_by_test_id("assignment-current").locator(".mnfst").click()
            page.wait_for_timeout(4000)
            page.get_by_label("Mark as Critical Load").first.click()
            # manifest_table.critical().first.click()
            manifest = manifest_table.manifest_list()[0].text_content()
            page.wait_for_timeout(7000)
            critical_truck_id = truck_id
            break

    page.wait_for_timeout(4000)
    fleet.close_().click()
    page.get_by_test_id("header_button_fleet").click()
    fleet.is_critical().click()
    page.wait_for_timeout(5000)

    if critical_truck_id != "":
        trucks = fleet.fleet_list()
        for truck in trucks:
            truck_id = truck.text_content()

            if truck_id == critical_truck_id:
                page.get_by_text(truck_id).first.click()

                assert (
                    page.get_by_test_id("assignment-current")
                    .page.get_by_test_id("ErrorIcon")
                    .is_visible()
                )
                page.get_by_test_id("assignment-current").click()
                assert (
                    manifest
                    == page.get_by_test_id(
                        "manifest-table_cell_manifest-id"
                    ).first.text_content()
                )
                break


def test_login(browser, url, username, password):
    """
    TC-14006
    Given: The user is on the login page
    When: User try to log in into ACTNx with unauthorized credentials
    THEN: the login attempt should fail
    AND: the user should remain on the login page
    When: User try to log in into ACTNx with authorized credentials
    Then:  The user should be successfully logged in
    And: Fleet view should appear

    """

    page_ = browser.new_page()
    page_.goto(url)
    login_page = LoginPage(page_)

    login_page.login("username", "password")

    page_.wait_for_timeout(5000)

    assert page_.get_by_text(
        "We can't seem to find your"
    ).is_visible(), "Login failed message not found"

    login_page.login(username, password)

    page_.wait_for_timeout(5000)

    assert (
        not page_.get_by_text("We can't seem to find your").is_visible()
        and page_.get_by_test_id("truck-list-container").is_visible()
    ), "User logged in"
    page_.wait_for_timeout(5000)


def test_comparison_view(page):
    """
    TC - 12817
    Given: The user is logged in
    When: The User picks two trucks to compare
    THEN: Tab with comparison will appear
    AND: the user will be able to use utilization filters without app crashing
    """

    fleet = FleetPage(page)
    truck_details = TruckDetails(page)

    page.wait_for_timeout(10000)

    div_elements = fleet.list_of_truck_pins()

    start_range = 2
    end_range = len(div_elements)
    i = random.randint(start_range, end_range)
    element_handle = fleet.pin(i)
    box = element_handle.bounding_box()

    center_x = box["x"] + box["width"] / 2
    center_y = box["y"] + box["height"] / 2

    page.mouse.move(center_x, center_y)
    page.mouse.click(center_x, center_y)

    page.wait_for_timeout(5000)

    truck_id_first = truck_details.truck().text_content()

    trucks = fleet.fleet_list()
    page.wait_for_timeout(3000)

    trucks[1].locator("div > button").click()
    truck_id_second = trucks[1].get_by_test_id("truck-name").text_content()

    fleet.compare().click()
    fleet.accept_comparison().click()

    assert fleet.truck_data_comparison().is_visible()

    truck_ids = page.locator("div.MuiStack-root.css-z0j22 > h6").all()

    assert truck_ids[0].text_content() == truck_id_first
    assert truck_ids[1].text_content() == truck_id_second

    for i in range(10):

        fleet.high_utilization_filter().click()

        assert (
            fleet.side_menu_bar().is_visible()
        ), "Side bar menu is not visible. Page went blank."

        fleet.medium_utilization_filter().click()

        assert (
            fleet.side_menu_bar().is_visible()
        ), "Side bar menu is not visible. Page went blank."

        fleet.low_utilization_filter().click()

        assert (
            fleet.side_menu_bar().is_visible()
        ), "Side bar menu is not visible. Page went blank."

        if i % 2 == 0:
            expect(fleet.all_filters()).to_contain_text(
                "3"
            ), f"The number of selected utilization filters is not correct. Should be 3."
        else:
            expect(fleet.all_filters()).not_to_contain_text(
                "3"
            ), f"The number of selected utilization filters is not correct. Should be 0."


def test_carrier_filter(page):
    """
    TC - 14041
    Given: The user is logged in
    When: The User clicks on carrier filter button
    THEN: The list with all available carriers will be shown: Christenson, Enru, Frasier, Hogan and Salem
    """

    fleet = FleetPage(page)
    fleet.carrier().click()

    assert fleet.get_by_label("Christenson").is_visible(), LOGGER.error(
        "Christenson is not visible in Carrier filter!"
    )
    assert fleet.get_by_label("Enru").is_visible(), LOGGER.error(
        "Enru is not visible in Carrier filter!"
    )
    assert fleet.get_by_label("Frasier").is_visible(), LOGGER.error(
        "Frasier is not visible in Carrier filter!"
    )
    assert fleet.get_by_label("Hogan").is_visible(), LOGGER.error(
        "Hogan is not visible in Carrier filter!"
    )
    assert fleet.get_by_label("Salem").is_visible(), LOGGER.error(
        "Salem is not visible in Carrier filter!"
    )


def test_fleet_view(page, assert_snapshot):
    """
    TC - 15265
    When: User logs in into UI
    Then: The fleet view will show and the fleet on the bar menu will be highlited
    AND: The list of trucks will be visible and the map with pins
    """

    fleet = FleetPage(page)
    page.wait_for_timeout(8000)
    fleet_button = page.get_by_role("button", name="Fleet", exact=True).screenshot(
        caret="initial"
    )
    page.wait_for_timeout(3000)

    assert_snapshot(fleet_button, "menu_bar/fleet_chosen.png"), LOGGER.error(
        "Fleet option on menu is not highlighted or has changed."
    )

    assert fleet.side_menu_bar().is_visible(), LOGGER.error(
        "Side menu bar is not visible"
    )
    page.wait_for_timeout(10000)

    assert len(fleet.list_of_truck_pins()) > 0, LOGGER.error(
        "There is no truck pins on map."
    )
    assert len(fleet.fleet_list()) > 0, LOGGER.error(
        "There  is no trucks on fleet list."
    )


def test_freight_view(page, assert_snapshot):
    """
    TC - 15265
    Given: The user is logged in
    When: The User goes into freight view
    THEN: The list with loads types will be listed
    AND: The freight on the menu bar will be highlighted
    AND: The pins with the loads will be on map

    """

    freight = FreightPage(page)
    freight.freight().click()
    page.wait_for_timeout(8000)
    freight_button = freight.freight().screenshot()
    page.wait_for_timeout(3000)

    assert_snapshot(freight_button, "menu_bar/freight_chosen.png"), LOGGER.error(
        "Freight option on menu is not highlighted or has changed"
    )

    assert freight.side_menu_bar().is_visible(), LOGGER.error(
        "Side menu bar is not visible"
    )

    assert len(freight.freight_pin_list()) > 0, LOGGER.error(
        "There is no truck pins on map."
    )

    assert freight.assigned_loads().is_visible(), LOGGER.error(
        "Missing assigned loads tab in Loads list."
    )
    assert freight.completed_loads().is_visible(), LOGGER.error(
        "Missing completed loads tab in Loads list."
    )
    assert freight.dispatched_loads().is_visible(), LOGGER.error(
        "Missing dispatched loads tab in Loads list."
    )
    assert freight.pending_loads().is_visible(), LOGGER.error(
        "Missing pending loads tab in Loads list."
    )
    assert freight.unassigned_loads().is_visible(), LOGGER.error(
        "Missing unassigned loads tab in Loads list."
    )
    assert freight.cancelled_loads().is_visible(), LOGGER.error(
        "Missing cancelled loads tab in Loads list."
    )


def test_external_freight_view(page, assert_snapshot):
    """
    TC - 15278
    Given: The user is logged in
    When: The User goes into external freight view
    THEN: The external freight summary will be listed with all the directions
    AND: The external freight on the menu bar will be highlighted
    AND: The locations of the loads will be on map

    """

    external_freight = ExternalFreightPage(page)
    external_freight.external_freight().click()
    page.wait_for_timeout(8000)
    external_freight_button = external_freight.external_freight().screenshot()
    page.wait_for_timeout(5000)

    assert_snapshot(
        external_freight_button, "menu_bar/external_freight_chosen.png"
    ), LOGGER.error("External Freight option on menu is not highlighted or has changed")

    assert external_freight.side_menu_bar().is_visible(), LOGGER.error(
        "Side menu bar is not visible"
    )

    assert external_freight.external_freight_summary().is_visible(), LOGGER.error(
        "External freight summary is not visible"
    )
    assert len(external_freight.freight_locations()) > 0

    assert external_freight.northeast().is_visible(), LOGGER.error(
        "Northeast direction is not visible on External Freight summary"
    )
    assert external_freight.north().is_visible(), LOGGER.error(
        "North direction is not visible on External Freight summary"
    )
    assert external_freight.east().is_visible(), LOGGER.error(
        "East direction is not visible on External Freight summary"
    )
    assert external_freight.southwest().is_visible(), LOGGER.error(
        "Southwest direction is not visible on External Freight summary"
    )
    assert external_freight.south().is_visible(), LOGGER.error(
        "South direction is not visible on External Freight summary"
    )
    assert external_freight.southeast().is_visible(), LOGGER.error(
        "Southeast direction is not visible on External Freight summary"
    )
    assert external_freight.west().is_visible(), LOGGER.error(
        "West direction is not visible on External Freight summary"
    )
    assert external_freight.northwest().is_visible(), LOGGER.error(
        "Northwest direction is not visible on External Freight summary"
    )


def test_track_and_trace_view(page, assert_snapshot):
    """
    TC - 15325
    Given: The user is logged in
    When: The User goes into T&T view
    THEN: The list with actual assignments should be shown
    AND: The Track & Trace on the menu bar will be highlighted
    """

    track_and_trace = TrackAndTracePage(page)
    track_and_trace.track_and_trace().click()
    page.wait_for_timeout(8000)
    track_and_trace_button = track_and_trace.track_and_trace().screenshot()

    page.wait_for_timeout(8000)

    assert_snapshot(
        track_and_trace_button, "menu_bar/track_and_trace_chosen.png"
    ), LOGGER.error("T&T option on menu is not highlighted or has changed")

    assert track_and_trace.side_menu_bar().is_visible(), LOGGER.error(
        "Side menu bar is not visible"
    )

    assert len(track_and_trace.table()) > 0, LOGGER.error("No data in table.")

    page.wait_for_timeout(6000)
    assert track_and_trace.trucks_number() == len(
        track_and_trace.table()
    ), LOGGER.error(
        "Number of items in the table is different from the number of trucks."
    )
    assert track_and_trace.search().is_visible(), LOGGER.error(
        "Search bar is not visible."
    )


def test_pagination(page):
    """
    TC - 14264
    Given: The user is logged in
    When: The User go through the trucks list and clicks on Actual Assignment that has more than 5 manifests
    THEN: The list of manifests will be shown
    AND: The user can change the number of rows per page
    THEN: List is displaying set amount of manifests
    """
    fleet = FleetPage(page)
    assignment_table = AssignmentTable(page)
    manifest_table = ManifestTable(page)
    page.wait_for_timeout(10000)
    trucks = fleet.fleet_list()
    assert len(trucks) > 0, "Number of trucks should be greater than 0."

    for truck in trucks:
        truck_id = truck.text_content()
        page.get_by_text(truck_id).first.wait_for(state="visible")
        page.wait_for_timeout(3000)
        page.get_by_text(truck_id).first.click()

        assignments = assignment_table.actual_assignment().all()
        assert (
            len(assignments) <= 1
        ), f"Truck can only have at most one actual assignment, but found {len(assignments)}."

        if len(assignments) > 0:

            manifests = assignments[0].locator('[class="mnfst"]').all()
            page.wait_for_timeout(3000)

            if len(manifests) > 5:
                assignments[0].click()
                page.wait_for_timeout(5000)
                number_of_manifests = len(manifest_table.manifest_list())
                page.wait_for_timeout(5000)
                assert number_of_manifests == 5, (
                    f"Truck id: {truck_id}. Number of displayed manifests differs from set amount of manifests"
                    f" Set default 5 rows per page, Total number of all manifests in this assignment: {manifest_table.number_of_all_manifests()} but is showing {number_of_manifests}"
                )

                manifest_table.rows_per_page().click()
                manifest_table.ten_rows_per_page().click()
                number_of_manifests = len(manifest_table.manifest_list())

                if manifest_table.number_of_all_manifests() < 10:
                    assert (
                        number_of_manifests == manifest_table.number_of_all_manifests()
                    ), (
                        f"Truck id: {truck_id}. Number of displayed manifests differs from set amount of manifests"
                        f" Set 10 rows per page, Total number of all manifests in this assignment: {manifest_table.number_of_all_manifests()} but is showing {number_of_manifests}"
                    )

                else:
                    assert number_of_manifests == 10, (
                        f"Truck id: {truck_id}. Number of displayed manifests differs from set amount of manifests"
                        f" Set 10 rows per page, Total number of all manifests in this assignment: {manifest_table.number_of_all_manifests()} but is showing {number_of_manifests}"
                    )

                manifest_table.rows_per_page().click()
                manifest_table.twenty_five_rows_per_page().click()
                number_of_manifests = len(manifest_table.manifest_list())

                if manifest_table.number_of_all_manifests() < 25:
                    assert (
                        number_of_manifests == manifest_table.number_of_all_manifests()
                    ), (
                        f"Truck id: {truck_id}. Number of displayed manifests differs from set amount of manifests"
                        f" Set 25 rows per page, Total number of all manifests in this assignment: {manifest_table.number_of_all_manifests()} but is showing {number_of_manifests}"
                    )
                else:
                    assert number_of_manifests == 25, (
                        f"Truck id: {truck_id}. Number of displayed manifests differs from set amount of manifests"
                        f" Set 25 rows per page, Total number of all manifests in this assignment: {manifest_table.number_of_all_manifests()} but is showing {number_of_manifests}"
                    )
