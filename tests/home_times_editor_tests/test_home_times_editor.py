import pytest
from pages.home_times_editor import *
import logging
from dateutil import parser
import pytz
from datetime import datetime
from dateutil.tz import gettz

LOGGER = logging.getLogger(__name__)


class TestHomeTimesEditor:

    @pytest.mark.test_case_id("14069")
    def test_left_value(self, page):
        """
        TC - 14069
        Given: Logged user in UI
        When: User goes to Home Times Editor
        Then: There values in left column will idicate left time to home start
        """

        ht_editor = HomeTimesEditorPage(page)

        page.wait_for_timeout(5000)

        if not ht_editor.hometimes_table().is_visible():
            logging.info("Cannot test left values because there is no hometimes.")
            return

        page.get_by_label("25").click()
        page.get_by_role("option", name="100").click()
        last = 0

        page.wait_for_timeout(7000)

        num_of_hometimes = ht_editor.number_of_hometimes()

        for i in range((num_of_hometimes // 100) + 1):
            for j in range(16):
                idx = 0
                page.wait_for_timeout(5000)
                hometimes = ht_editor.list_of_hometimes()
                hometimes.pop(0)

                ids = [
                    h.get_by_test_id("manifest-table_id_label").text_content()
                    for h in hometimes
                ]

                page.wait_for_timeout(4000)

                if j > 0 and last in ids:
                    idx = ids.index(last) + 1
                if j > 0 and ids.index(last) == len(ids) - 1:
                    break

                left = []
                start = []

                for s in hometimes:
                    start.append(s.locator('[data-field="starts_at"]').text_content())

                hours_left = '[data-field="hours_left"]'
                for h in hometimes:
                    left.append(h.locator(hours_left).text_content().split(" ")[0])

                tzinfos = {
                    "CDT": gettz("America/Chicago"),  # Central Daylight Time
                }
                central = pytz.timezone("America/Chicago")
                current_date_cdt = datetime.now(central)
                for s, l, d in zip(start[idx:], left[idx:], hometimes[idx:]):
                    formatted_date_str = s[:10] + " " + s[10:]
                    dt = parser.parse(formatted_date_str, tzinfos=tzinfos)
                    l = int(l.replace(",", ""))

                    if dt.tzinfo is None:
                        given_date = central.localize(dt)
                    else:
                        given_date = dt.astimezone(central)

                    # Calculate the difference
                    time_difference = int(
                        (given_date - current_date_cdt).total_seconds() / 3600
                    )

                    id = d.get_by_test_id("manifest-table_id_label").text_content()

                    if time_difference > 0:
                        assert (
                            time_difference == l
                        ), f"HT: {id} has start: {given_date} but `left` value indicates: {l} instead of {time_difference}"
                    else:
                        assert (
                            l == 0
                        ), f"HT: {id} already has stared in: {given_date} but `left` value indicates: {l} instead of 0"

                last = ids[len(ids) - 1]
                page.mouse.move(800, 400)
                page.mouse.down()
                page.mouse.wheel(delta_x=0, delta_y=550)

            if i < num_of_hometimes // 100:
                ht_editor.next_page().click()
