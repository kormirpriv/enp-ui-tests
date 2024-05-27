import pytest
import random
from pages.fleet_page import *
from pages.my_freight_page import *
from pages.base_page import *
from playwright.sync_api import Page
import re
import logging

LOGGER = logging.getLogger(__name__)


def location_tab(freight):
    if not freight.view_manifest_list().is_visible():
        freight.all_locations_button().click()
        location_list = freight.locations_list()
        for i in range(1, len(location_list)):
            location_list[i].click()
            yield
            freight.locations_return().click()
    else:
        yield


class TestFreight:
    def test_freight_view(self, page, assert_snapshot):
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
        page.wait_for_timeout(5000)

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
        assert freight.dispatched_loads().is_visible(), LOGGER.error(
            "Missing dispatched loads tab in Loads list."
        )
        assert freight.unassigned_loads().is_visible(), LOGGER.error(
            "Missing unassigned loads tab in Loads list."
        )
        assert freight.cancelled_loads().is_visible(), LOGGER.error(
            "Missing cancelled loads tab in Loads list."
        )

    @pytest.mark.xdist_group(name="group1")
    def test_freight_list_filtering(self, page: Page):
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
    def test_filtering_by_status(self, page: Page):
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
            "D - Dispatched",
            "U - Unassigned",
            "X - Cancelled",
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
    def test_filtering_by_id(self, page: Page):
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
    def test_filtering_by_weight_length(self, page: Page):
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

    @pytest.mark.test_case_id("14371")
    def test_location_tab(self, page):
        """
        TC - 14371
        Given: Logged user in UI in Freight view
        When: User clicks on any pin on the map
        Then: The location tab will pop up
        And: It should contain Location Name, Location Type and Hours of Operation
        """

        freight = FreightPage(page)
        location_tab_ = LocationTab(page)

        freight.freight().click()
        page.wait_for_timeout(5000)
        pin_list = freight.freight_pin_list()
        assert len(pin_list) > 0, f"There is no data in the mapin freight view."
        page.wait_for_timeout(10000)
        num_elements = int(len(pin_list) * 0.2)
        pin_subset = random.sample(pin_list, num_elements)

        for p in pin_subset:
            box = p.bounding_box()
            center_x = box["x"] + box["width"] / 2
            center_y = box["y"] + box["height"] / 2
            page.mouse.click(408, 549)
            page.mouse.move(center_x, center_y)
            page.mouse.click(center_x, center_y)
            page.wait_for_timeout(3000)

            if not page.locator(".sidebar").first.is_visible():
                page.mouse.click(center_x, center_y)

            if page.locator(".sidebar").first.is_visible():

                for locations in location_tab(freight):

                    assert (
                        location_tab_.location().is_visible()
                    ), f"Location is not visible"
                    location = location_tab_.location().text_content()

                    assert (
                        location_tab_.location_name().is_visible()
                    ), f"Location name is not visible"
                    name = location_tab_.location_name().text_content()

                    assert (
                        location_tab_.coordinates().is_visible()
                    ), f"Coordinates not visible"
                    coordinates = location_tab_.coordinates().text_content()

                    assert (
                        location_tab_.hours_of_operation().is_visible()
                    ), f"Hours of operation not visible"
                    hours_of_operation = (
                        location_tab_.hours_of_operation().text_content()
                    )

                    assert (
                        location_tab_.location_type().is_visible()
                    ), f"Location type is not visible"
                    location_type = location_tab_.location_type().text_content()

                    def validate_date_field(field):
                        placeholder = "-- - --"
                        # Regular expression to match the date format 'HH:MM TZ - HH:MM TZ'
                        date_pattern = (
                            r"^\d{2}:\d{2} [A-Z]{2,4} - \d{2}:\d{2} [A-Z]{2,4}$"
                        )
                        if field == placeholder:
                            return True

                        if re.match(date_pattern, field):
                            return True

                        return False

                    assert validate_date_field(hours_of_operation), logging.info(
                        f"Hours of operation in incorrect format. {hours_of_operation}"
                    )

                    pattern = re.compile(r"^[a-zA-Z\s]+,\s[A-Z]{2}$")

                    assert pattern.match(
                        location
                    ), f"Input is not a valid 'City, ST' format. {location}"

                    assert name != "", logging.info("Name of location is empty string")

                    pattern = re.compile(r"^-?\d{1,3}\.\d+, -?\d{1,3}\.\d+$")

                    assert pattern.match(
                        coordinates
                    ), f"Input is not a valid coordinate format. {coordinates}"
                    assert location_type != "", logging.info(
                        "Location Type is empty string"
                    )

                freight.close_freight_detail().click()
