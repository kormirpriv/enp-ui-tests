import os
import pytest
from playwright.async_api import async_playwright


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
