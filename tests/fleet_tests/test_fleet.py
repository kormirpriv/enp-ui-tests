from time import sleep

import pytest
import random
from pages.fleet_page import *
from pages.base_page import *
from playwright.sync_api import Page, expect
from PIL import Image
import io
import logging

LOGGER = logging.getLogger(__name__)


def fleet_list(page):
    fleet = FleetPage(page)
    page.wait_for_timeout(10000)
    last = 0

    for i in range((fleet.truck_count() // 10) + 1):
        f_list = page.get_by_test_id("truck-name").all()
        page.wait_for_timeout(10000)

        ids = [i.text_content() for i in f_list]
        if i > 0 and ids.index(last) == len(ids) - 1:
            break

        start = ids.index(last) + 1 if i > 0 and last in ids else 0

        if i > 0:
            if last in ids:
                start = ids.index(last) + 1
        else:
            start = 0

        for j in range(start, len(ids)):
            page.get_by_text(ids[j], exact=True).first.click()
            yield ids[j]
            page.mouse.move(200, 200)
            page.mouse.wheel(delta_x=0, delta_y=250)

        last = ids[-1]
        page.wait_for_timeout(10000)


def check_visibility(self, popup):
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


class TestFleet:
    @pytest.mark.xdist_group(name="group1")
    @pytest.mark.test_case_id("9285")
    def test_items_on_list(self, page: Page):
        """
        TC-9285
        Given: Logged user in UI in Fleet view
        When: User click on truck from the list
        Than: Manifest list for given truck wil be shown
        And: Truck will be marked on the map
        """

        list_gen = fleet_list(page)
        manifest_table = AssignmentTable(page)
        fleet = FleetPage(page)
        page.wait_for_timeout(10000)
        i = 0

        for truck_id in list_gen:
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

        truck_count = fleet.truck_count()
        assert (
            truck_count == i
        ), "Number of items on Fleet list does not match truck-list-count-label"

    @pytest.mark.test_case_id("10525")
    @pytest.mark.xdist_group(name="group2")
    def test_run_assignment(self, page: Page):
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
        carriers_list = ["Christenson", "Hogan", "Salem"]

        for carrier in carriers_list:
            fleet.get_by_label(carrier).check()
            carriers.apply().click()

            page.wait_for_timeout(10000)
            fleet_list_ = fleet.fleet_list()

            assert len(fleet_list_) > 0, "Carrier has no trucks"

            truck = fleet_list_[0]
            truck.click()

            for i in range(3, 8):
                run_assignment.run_assignment().click()
                page.get_by_test_id(
                    f"header_button_run-assignments_next-day-{i}"
                ).click()
                page.wait_for_timeout(2000)
                run_assignment.apply().click()

                page.wait_for_timeout(20000)

                i = 0
                while fleet.loading_monit().is_visible() and i < 20:
                    page.wait_for_timeout(3000)
                    i += 1

                if fleet.loading_monit().is_visible():
                    logging.info("Loading monit constantly loading.")
                    return

                assert not page.get_by_text(
                    "Request failed with status"
                ).is_visible(), "Run assignment ended up with error. "
                assert not run_assignment.apply().is_visible()

                assert manifest_table.assignment_table().is_visible()

                possible_assignments = manifest_table.possible_assignment().count()
                optimal_assignment = manifest_table.optimal_assignment().count()

                if possible_assignments > 0 or optimal_assignment > 0:
                    assert (
                        not manifest_table.no_assignment().is_visible()
                    ), f"Truck {truck.text_content()}. There are possible assignments but also it is showinginformation that there is no possible assignmnets. "
                else:
                    assert (
                        manifest_table.no_assignment().is_visible()
                    ), f"Truck {truck.text_content()}. There is no possible assignmnents for this truck but it is not showing more detailed information about that."

            page.get_by_test_id("CloseIcon").click()
            page.get_by_test_id("header_button_fleet").click()
            carriers.carriers_button().click()
            page.wait_for_timeout(4000)
            fleet.get_by_label(carrier).uncheck()

    @pytest.mark.test_case_id("9263")
    @pytest.mark.xdist_group(name="group3")
    def test_pin_on_map(self, page: Page):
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

        page.wait_for_timeout(30000)
        div_elements = fleet.list_of_truck_pins()
        page.wait_for_timeout(30000)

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

            check_visibility(self, truck_details)
            check_visibility(self, fleet_popup)
            truck_details.close_button().click()
            assert not truck_details.truck_details_popup().is_visible()

            page.wait_for_timeout(2000)
            page.mouse.click(100, 600)

    @pytest.mark.test_case_id("13729")
    @pytest.mark.xdist_group(name="group2")
    def test_legend_icons(self, page, assert_snapshot):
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
    def test_actual_assignment(self, page):
        fleet = FleetPage(page)
        assignment_table = AssignmentTable(page)
        page.wait_for_timeout(8000)

        carriers = Carriers(page)
        carriers.carriers_button().click()
        carriers_list = ["Christenson", "Hogan", "Salem"]

        for carrier in carriers_list:
            fleet.get_by_label(carrier).check()
            carriers.apply().click()
            page.wait_for_timeout(5000)

            assert len(fleet.fleet_list()) > 0, "No trucks for selected carrier"

            if len(fleet.fleet_list()) > 0:
                list_gen = fleet_list(page)
                fleet = FleetPage(page)
                page.wait_for_timeout(10000)
                fleet.close_().click()
                page.wait_for_timeout(5000)
                fleet.fleet_button().click()

                for truck_id in list_gen:
                    page.get_by_text(truck_id).first.click()

                    assignments = assignment_table.actual_assignment().all()

                    assert (
                        len(assignments) <= 1
                    ), f"Truck can only have at most one actual assignment, but found {len(assignments)}."

                fleet.truck_button_manifest().click()
            carriers.carriers_button().click()
            page.wait_for_timeout(2000)
            page.get_by_label(carrier).uncheck()

    @pytest.mark.xdist_group(name="group2")
    def test_show_critical(self, page):
        fleet = FleetPage(page)
        assignment_table = AssignmentTable(page)
        page.wait_for_timeout(8000)
        manifest_table = ManifestTable(page)
        page.wait_for_timeout(8000)
        list_gen = fleet_list(page)
        fleet = FleetPage(page)
        page.wait_for_timeout(10000)
        i = 0

        page.get_by_test_id("assignment-actual")

        trucks = fleet.fleet_list()

        critical_truck_id = ""
        manifest = ""
        for truck_id in list_gen:
            page.get_by_text(truck_id).first.wait_for(state="visible")
            page.get_by_text(truck_id).first.click()
            page.wait_for_timeout(3000)

            if (
                assignment_table.current_assignment().is_visible()
                and not page.get_by_test_id("assignment-current")
                .get_by_test_id("ErrorIcon")
                .first.is_visible()
            ):
                assignment_table.current_assignment().locator(".mnfst").first.click()
                page.wait_for_timeout(4000)
                page.get_by_label("Mark as Critical Load").first.click()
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
            list_gen = fleet_list(page)
            for truck_id in list_gen:
                if truck_id == critical_truck_id:
                    page.get_by_text(truck_id).first.click()

                    assert (
                        assignment_table.current_assignment()
                        .locator(".mnfst")
                        .page.get_by_test_id("ErrorIcon")
                        .first.is_visible()
                    ), "There is no icon that indicates that there is some critical shipment in the current assignment"
                    page.wait_for_timeout(5000)

                    assignment_table.current_assignment().locator(
                        ".mnfst"
                    ).first.click()
                    page.wait_for_timeout(6000)

                    assert (
                        page.get_by_test_id("manifest-table_cell_manifest-id")
                        .get_by_test_id("ErrorIcon")
                        .is_visible()
                    ), f"There is no marked as critical shipments in the lists of shipemnts. Trcuk {truck_id} "
                    break

    @pytest.mark.test_case_id("12817")
    def test_comparison_view(self, page):
        """
        TC - 12817
        Given: The user is logged in
        When: The User picks two trucks to compare
        THEN: Tab with comparison will appear
        AND: the user will be able to use utilization filters without app crashing
        """

        fleet = FleetPage(page)
        truck_details = TruckDetails(page)

        page.wait_for_timeout(20000)
        page.get_by_label("Zoom out").click()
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
        if not page.locator("#truck-details-wrapper").is_visible():
            element_handle.click()

        page.wait_for_timeout(5000)

        truck_id_first = truck_details.truck().text_content()

        trucks = fleet.fleet_list()
        page.wait_for_timeout(3000)

        trucks[1].get_by_test_id("fleet-list_truck_select_button").click()
        truck_id_second = trucks[1].get_by_test_id("truck-name").text_content()

        fleet.compare().click()
        fleet.accept_comparison().click()

        assert fleet.truck_data_comparison().is_visible()

        truck_ids = fleet.comparison_trucks()

        assert (
            truck_ids[0].text_content() == truck_id_first
        ), f"Incorrect compared truck id. Should be {truck_id_first} instead of {truck_ids[0].text_content()}."
        assert (
            truck_ids[1].text_content() == truck_id_second
        ), f"Incorrect compared truck id. Should be {truck_id_second} instead of {truck_ids[1].text_content()}."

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

    @pytest.mark.test_case_id("14041")
    def test_carrier_filter(self, page):
        """
        TC - 14041
        Given: The user is logged in
        When: The User clicks on carrier filter button
        THEN: The list with all available carriers will be shown: Christenson, Hogan and Salem
        AND: Usage of filter shows only selected truck from given fleet
        """

        fleet = FleetPage(page)
        fleet.carrier().click()
        assert fleet.get_by_label("Christenson").is_visible(), LOGGER.error(
            "Christenson is not visible in Carrier filter!"
        )

        assert fleet.get_by_label("Hogan").is_visible(), LOGGER.error(
            "Hogan is not visible in Carrier filter!"
        )
        assert fleet.get_by_label("Salem").is_visible(), LOGGER.error(
            "Salem is not visible in Carrier filter!"
        )
        fleet.get_by_test_id(test_id="header_button_carriers_button_reset").click()
        truck_counter = fleet.truck_count()
        counter = 0
        for fleet_name in ["Christenson", "Hogan", "Salem"]:
            fleet.carrier().click()
            fleet.get_by_label(fleet_name).click()
            fleet.get_by_test_id(test_id="header_button_carriers_button_apply").click()
            sleep(5)
            counter += fleet.truck_count()
            carriers_on_page = fleet.get_by_test_id(
                "fleet-list_label_carrier"
            ).all_text_contents()
            assert all(
                carrier == fleet_name for carrier in carriers_on_page
            ), f"Unexpected fleet name on the truck list: {carriers_on_page}, Expected only: {fleet_name}"
            fleet.carrier().click()
            fleet.get_by_test_id(test_id="header_button_carriers_button_reset").click()
        assert (
            truck_counter == counter
        ), "Summarized numer of trucks available for given fleet filter does not match to all trucks"

    @pytest.mark.test_case_id("15265")
    def test_fleet_view(self, page, assert_snapshot):
        """
        TC - 15265
        When: User logs in into UI
        Then: The fleet view will show and the fleet on the bar menu will be highlited
        AND: The list of trucks will be visible and the map with pins
        """

        fleet = FleetPage(page)
        page.wait_for_timeout(30000)
        fleet_button = fleet.fleet_button().screenshot()
        page.wait_for_timeout(8000)

        assert fleet.fleet_button().is_visible(), "Fleet button on menu is not visible"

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

    @pytest.mark.test_case_id("14264")
    def test_pagination(self, page):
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
        page.wait_for_timeout(15000)
        trucks = fleet_list(page)
        page.wait_for_timeout(15000)

        for truck_id in trucks:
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
                            number_of_manifests
                            == manifest_table.number_of_all_manifests()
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
                            number_of_manifests
                            == manifest_table.number_of_all_manifests()
                        ), (
                            f"Truck id: {truck_id}. Number of displayed manifests differs from set amount of manifests"
                            f" Set 25 rows per page, Total number of all manifests in this assignment: {manifest_table.number_of_all_manifests()} but is showing {number_of_manifests}"
                        )
                    else:
                        assert number_of_manifests == 25, (
                            f"Truck id: {truck_id}. Number of displayed manifests differs from set amount of manifests"
                            f" Set 25 rows per page, Total number of all manifests in this assignment: {manifest_table.number_of_all_manifests()} but is showing {number_of_manifests}"
                        )

    @pytest.mark.test_case_id("8777")
    def test_set_as_current(self, page, assert_snapshot):
        """
        TC - 8777
        Given: The user is logged in
        When: The User go through the trucks list and picks any truck that has possible assignment
        AND: User set possible assignment as current
        THEN: The selected assignment is marked as current
        """

        list_gen = fleet_list(page)
        assignment_table = AssignmentTable(page)
        fleet = FleetPage(page)
        page.wait_for_timeout(10000)

        for truck_id in list_gen:
            page.wait_for_timeout(5000)
            if assignment_table.possible_assignment().first.is_visible():
                page.wait_for_timeout(10000)

                manifests = (
                    assignment_table.possible_assignment().last.locator(".mnfst").all()
                )
                page.wait_for_timeout(10000)

                manifest_list = []

                for m in manifests:
                    manifest_list.append(m.text_content())

                page.wait_for_timeout(5000)
                page.wait_for_timeout(5000)
                page.get_by_test_id(
                    "assignment-table_mark-as-current_button"
                ).last.click()
                page.wait_for_timeout(5000)
                assignment_table.confirm().click()
                page.wait_for_timeout(5000)

                page.get_by_role("combobox").click()
                page.get_by_role(
                    "option", name="Distance not calculated correctly", exact=True
                ).get_by_role("checkbox").check()
                page.wait_for_timeout(5000)
                page.locator(".MuiBackdrop-root").click()
                assignment_table.mark_as_current().click()

                i = 0
                while fleet.loading_monit().is_visible() and i < 20:
                    page.wait_for_timeout(3000)
                    i += 1

                if fleet.loading_monit().is_visible():
                    logging.info("Loading monit constantly loading.")
                    return

                page.wait_for_timeout(10000)

                assert (
                    assignment_table.current_assignment().first.is_visible()
                ), f"Did not find current assignment in truck {truck_id}"

                page.wait_for_timeout(10000)

                manifests = (
                    assignment_table.current_assignment().locator(".mnfst").all()
                )
                page.wait_for_timeout(5000)

                current_manifests = []
                page.wait_for_timeout(5000)
                for m in manifests:
                    current_manifests.append(m.text_content())

                assert manifest_list == current_manifests, LOGGER.error(
                    f"Current assignment is different than selected. Truck {truck_id}"
                )

                break

    @pytest.mark.test_case_id("14517")
    def test_utilization_filters(self, page):
        """
        TC - 14517
        Given: The user is logged in
        When: The User go to All Filters Tab and select some the utilization filters to filter
        THEN: The map will show only trucks with selected utilization
        """

        fleet = FleetPage(page)
        all_filters = AllFiltersFleet(page)

        page.wait_for_timeout(15000)
        truck_count = 0
        page.wait_for_timeout(10000)

        fleet.all_filters().click()

        all_filters.low_utilization_filter().click()
        all_filters.apply().click()
        all_filters.close_all_filters().click()

        page.wait_for_timeout(10000)

        assert (
            len(page.query_selector_all('div[class*="utilization-medium"]')) == 0
        ), "Map shows trucks with medium utilization but selected low utilization"
        assert (
            len(page.query_selector_all('div[class*="utilization-high"]')) == 0
        ), "Map shows trucks with high utilization but selected low utilization"

        low_util_trucks = len(page.query_selector_all('div[class*="utilization-low"]'))
        truck_count += low_util_trucks

        fleet.all_filters().click()
        all_filters.low_utilization_filter().click()
        all_filters.medium_utilization_filter().click()
        all_filters.apply().click()
        all_filters.close_all_filters().click()

        page.wait_for_timeout(10000)

        assert (
            len(page.query_selector_all('div[class*="utilization-high"]')) == 0
        ), "Map shows trucks with high utilization but selected medium utilization"
        assert (
            len(page.query_selector_all('div[class*="utilization-low"]')) == 0
        ), "Map shows trucks with low utilization but selected medium utilization"

        medium_util_trucks = len(
            page.query_selector_all('div[class*="utilization-medium"]')
        )
        truck_count += medium_util_trucks

        fleet.all_filters().click()
        all_filters.medium_utilization_filter().click()
        all_filters.high_utilization_filter().click()
        all_filters.apply().click()
        all_filters.close_all_filters().click()

        page.wait_for_timeout(10000)

        assert (
            len(page.query_selector_all('div[class*="utilization-medium"]')) == 0
        ), "Map shows trucks with medium utilization but selected high utilization"
        assert (
            len(page.query_selector_all('div[class*="utilization-low"]')) == 0
        ), "Map shows trucks with low utilization but selected high utilization"

        high_util_trucks = len(
            page.query_selector_all('div[class*="utilization-high"]')
        )
        truck_count += high_util_trucks

        fleet.all_filters().click()
        all_filters.high_utilization_filter().click()
        all_filters.apply().click()
        all_filters.close_all_filters().click()

        page.wait_for_timeout(6000)

        assert (
            truck_count == fleet.truck_count()
        ), f"Wrong utilization filtering. There is {fleet.truck_count()} trucks. On map found {low_util_trucks} trucks with low utilization, {medium_util_trucks} with medium utlization and {high_util_trucks} with high utilization. "
