from pages.track_and_trace import *
import logging

LOGGER = logging.getLogger(__name__)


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
