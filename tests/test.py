import os
import time
import pytest
from playwright.async_api import async_playwright
from playwright.sync_api import sync_playwright
import time
import random
import asyncio
import pytest_asyncio


@pytest.mark.asyncio
async def test_items_on_list():
    """
    TC-9285
    Given: Logged user in UI in Fleet view
    When: User click on truck from the list
    Than: Manifest list for given truck wil be shown
    And: Truck will be marked on the map
    """

    async with async_playwright() as p:
        chromium = p.chromium
        browser = await chromium.launch(headless=False)
        page = await browser.new_page()
        host = os.environ.get("HOST")
        await page.goto(host)

        time.sleep(5)

        truck_list_test_id = "truck-list-container"
        truck_test_id = "truck-name"
        count_test_id = "truck-list-count-label"

        await page.wait_for_selector(f'[data-testid="{truck_list_test_id}"]')
        parent_div_locator = page.locator(f'[data-testid="{truck_list_test_id}"]')
        trucks = await parent_div_locator.get_by_test_id(truck_test_id).all()
        truck_count = int(await page.get_by_test_id(f"{count_test_id}").text_content())
        assert len(trucks) > 0, "Number of trucks should be greater than 0."

        i = 0

        for truck in trucks:
            manifest_table_id = "truck-manifest-table"
            truck_id = await truck.text_content()

            await page.get_by_text(truck_id).scroll_into_view_if_needed()
            await page.get_by_text(truck_id).click()

            await page.wait_for_selector(f'[data-testid="{manifest_table_id}"]')

            assert await page.get_by_test_id(
                manifest_table_id
            ).is_visible(), "Manifest table is not visible."
            assert (
                truck_id in await page.get_by_role("banner").text_content()
            ), "Truck ID in manifest does not match the one selected from the list."
            assert await page.get_by_role(
                "button", name=truck_id, exact=True
            ).is_visible(), "Pin with selected Truck is not visible on the map."

            i += 1

        assert (
            truck_count == i
        ), "Number of items on Fleet list does not match truck-list-count-label"

    await browser.close()


@pytest.mark.asyncio
async def test_run_assignment():
    """
    TC - 10525
    Given: Logged user in UI in Fleet view
    When: User picks any carrier from filter "Carriers"
    And: From the given fleet choose a truck and use on it 'Run Assignments' for any time horizon
    Then: Run assignment works after applying filter
    """
    async with async_playwright() as p:
        chromium = p.chromium
        browser = await chromium.launch(headless=False)
        page = await browser.new_page()
        host = os.environ.get("HOST")
        await page.goto(host)

        await page.get_by_role("button", name="Carriers").click()
        carriers_locator = ".PrivateSwitchBase-input.css-1m9pwf3"
        carriers = await page.locator(carriers_locator).all()

        truck_list_test_id = "truck-list-container"
        truck_test_id = "truck-name"

        p_assignmt_locator = "assignment-possible"
        no_assigments_locator = ".MuiBox-root.css-1svj9sf"
        manifest_table_id = "truck-manifest-table"

        for carrier in carriers:
            await carrier.check()
            await page.get_by_role("button", name="Apply").click()
            time.sleep(1)

            await page.wait_for_selector(f'[data-testid="{truck_list_test_id}"]')
            parent_div_locator = page.locator(f'[data-testid="{truck_list_test_id}"]')
            truck = parent_div_locator.get_by_test_id(truck_test_id).nth(0)
            await truck.click()

            await page.get_by_role("button", name="Run Assignments").click()
            await page.get_by_label('Next 3 days').click()
            await page.get_by_role("button", name="Apply").click()
            time.sleep(1)
            assert not await page.get_by_role("button", name="Apply").is_visible()
            time.sleep(1)
            assert await page.get_by_test_id(manifest_table_id).is_visible()

            possible_assignments = await page.get_by_test_id(p_assignmt_locator).count()

            if possible_assignments == 0:
                assert await page.locator(no_assigments_locator).is_visible()
            else:
                assert not page.locator(no_assigments_locator).is_visible()

            await page.get_by_role("button", name="Truck").click()
            await page.get_by_role("button", name="Carriers").click()
            time.sleep(1)
            await carrier.uncheck()
            time.sleep(1)

@pytest.mark.asyncio
async def test_pin_on_map():
    """
    TC-9263
    Given: Logged user in UI in Fleet view
    When: User click on truck pin on the map
    Then: Two truck info details info should appear
    And: Map will be zoomed in for only selected truck
    """

    async with async_playwright() as p:
        chromium = p.chromium
        browser = await chromium.launch(headless=False)
        context = await browser.new_context()
        page = await context.new_page()
        host = os.environ.get("HOST")
        await page.goto(host)

        await page.wait_for_selector("div.icon.truck-map-pin-icon.with-truck")
        pane = page.locator("div.icon.truck-map-pin-icon.with-truck")
        div_elements = await pane.all()

        start_range = 2
        end_range = len(div_elements)
        len_ = 5
        random_numbers = random.sample(range(start_range, end_range + 1), len_)

        truck_details_wrapper = "#truck-details-wrapper"
        fleet_popup_info = ".fleet-popup-info"

        for i in random_numbers:
            pin = f".leaflet-pane.leaflet-marker-pane > div:nth-child({i})"
            await page.wait_for_selector(pin)
            element_handle = page.locator(pin)

            parent_div = element_handle.locator(".content")
            child_div = parent_div.locator("div")

            data_testid = await child_div.get_attribute("data-testid")
            pin_ = page.get_by_test_id(data_testid)
            box = await pin_.bounding_box()

            center_x = box["x"] + box["width"] / 2
            center_y = box["y"] + box["height"] / 2

            await page.mouse.move(center_x, center_y)
            await page.mouse.wheel(delta_x=-100, delta_y=-100)

            time.sleep(2)

            data_testid = await child_div.get_attribute("data-testid")
            pin_ = page.get_by_test_id(data_testid)
            box = await pin_.bounding_box()

            center_x = box["x"] + box["width"] / 2
            center_y = box["y"] + box["height"] / 2

            await page.mouse.click(408, 549)

            time.sleep(2)

            await page.mouse.move(center_x, center_y)
            await page.mouse.click(center_x, center_y)

            time.sleep(1)

            if (
                await page.locator(truck_details_wrapper)
                .get_by_role("button")
                .nth(1)
                .is_visible()
            ):
                if await page.locator(fleet_popup_info).is_visible():
                    await page.wait_for_selector(truck_details_wrapper)
                    await _truck_details(page, truck_details_wrapper)
                    await _truck_details(page, fleet_popup_info)

                await page.locator(truck_details_wrapper).get_by_role("button").nth(
                    1
                ).click()

            time.sleep(3)
            await page.mouse.click(408, 549)
            time.sleep(4)


@pytest.mark.asyncio
async def _truck_details(page, details):
    # TODO change selecting locators from hardcoding to selecting from id/testid

    truck_details = page.locator(details)

    minimize_icon = page.get_by_test_id("MinimizeIcon")
    truck_id = '[class="state"]'
    carrier = "div.top > div > div.header.MuiBox-root.css-0 > div.MuiBox-root.css-1nzhdzo > div > div:nth-child(2) > div:nth-child(1)"
    status = "div.top > div > div.header.MuiBox-root.css-0 > div.MuiBox-root.css-1nzhdzo > div > div:nth-child(2) > div:nth-child(2)"
    last_updated = (
        "div.MuiBox-root.css-1nzhdzo > div > div:nth-child(1) > div:nth-child(1)"
    )
    last_updated_value = (
        "div.MuiBox-root.css-1nzhdzo > div > div:nth-child(1) > div:nth-child(2)"
    )

    driver_id = ".section .property-field:nth-child(1) .property-label"
    current_location = ".section .property-field:nth-child(2) .property-label"
    revenue = ".section .property-field:nth-child(3) .property-label"
    destination = ".section .property-field:nth-child(4) .property-label"
    eta = ".section .property-field:nth-child(5) .property-label"
    pta = ".section .property-field:nth-child(6) .property-label"

    driver_value_selector = ".section .property-field:nth-child(1) .property-value.bold"
    current_location_value = (
        ".section .property-field:nth-child(2) .property-value.bold"
    )
    revenue_value = ".section .property-field:nth-child(3) .property-value.bold"
    destination_value = ".section .property-field:nth-child(4) .property-value.bold"
    eta_value = ".section .property-field:nth-child(5) .property-value.bold"
    pta_value_selector = ".section .property-field:nth-child(6) .property-value.bold"

    time_remaining_label = "div.schedule-label"

    clock_icon = "TimerOutlinedIcon"
    eight_hour_clock_locator = truck_details.get_by_test_id(clock_icon).nth(0)
    eleven_clock_locator = truck_details.get_by_test_id(clock_icon).nth(1)
    fourteen_clock_locator = truck_details.get_by_test_id(clock_icon).nth(2)
    seventy_clock_locator = truck_details.get_by_test_id(clock_icon).nth(3)

    truck_without_driver = await truck_details.get_by_test_id(
        "PersonOffIcon"
    ).is_visible()

    assert await truck_details.is_visible(), f"{details} is not visible"

    if details == ".fleet-popup-info":
        assert await page.get_by_role(
            "button", name="Hide Actual Assignment"
        ).is_visible(), (
            f"Hide Actual Assignment button is not visible on {details} window."
        )
    else:
        current_assign = "current-assignment-button"
        assert await truck_details.get_by_test_id(
            current_assign
        ).is_visible(), f"Current Assignment button is not visible on {details} window."

    possible_assign = "possible-assignment-button"

    assert (
        await minimize_icon.is_visible()
    ), f"minimize icon on {details} window is not visible"

    assert await truck_details.locator(
        truck_id
    ).is_visible(), f"truck id on {details} is not visible"

    assert await truck_details.locator(
        carrier
    ).is_visible(), f"Carier is not visible on {details} window"

    if not truck_without_driver:
        assert await truck_details.locator(
            status
        ).is_visible(), f"Status is not visible on {details} window."
        assert await truck_details.locator(
            last_updated
        ).is_visible(), f"Last updated is not visible on {details} window."
        assert await truck_details.locator(
            last_updated_value
        ).is_visible(), f"Last updated value is not visible on {details} window."

        assert await truck_details.locator(
            driver_id
        ).is_visible(), f"Driver id is not visible on {details} window."
        assert await truck_details.locator(
            current_location
        ).is_visible(), f"Current Location is not visible on {details} window."
        assert await truck_details.locator(
            revenue
        ).is_visible(), f"Revenue is not visible on {details} window."
        assert await truck_details.locator(
            destination
        ).is_visible(), f"Destination is not visible on {details} window."
        assert await truck_details.locator(
            eta
        ).is_visible(), f"ETA is not visible on {details} window."
        assert await truck_details.locator(
            pta
        ).is_visible(), f"PTA is not visible on {details} window."

        assert await truck_details.locator(
            driver_value_selector
        ).is_visible(), f"Driver ID value is not visible on {details} window."
        assert await truck_details.locator(
            current_location_value
        ).is_visible(), f"Current location value is not visible on {details} window."
        assert await truck_details.locator(
            revenue_value
        ).is_visible(), f"Revenue value is not visible on {details} window."
        assert await truck_details.locator(
            destination_value
        ).is_visible(), f"Destination value is not visible on {details} window."
        assert await truck_details.locator(
            eta_value
        ).is_visible(), f"ETA value is not visible on {details} window."
        assert await truck_details.locator(
            pta_value_selector
        ).is_visible(), f"PTA value is not visible on {details} window."

        assert (
            await eight_hour_clock_locator.is_visible()
        ), f"8 hour clock is not visible on {details} window."
        assert (
            await eleven_clock_locator.is_visible()
        ), f"11 hour clock is not visible on {details} window."
        assert (
            await fourteen_clock_locator.is_visible()
        ), f"14 hour clock is not visible on {details} window."
        assert (
            await seventy_clock_locator.is_visible()
        ), f"70 hour clock is not visible on {details} window."

        assert await truck_details.locator(
            time_remaining_label
        ).is_visible(), f"Time remaining is not visible on {details} window."
        assert await truck_details.get_by_test_id(
            possible_assign
        ).is_visible(), f"Possible assignment is not visible on {details} window."

