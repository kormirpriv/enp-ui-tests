from pages.external_freight_page import *
import logging

LOGGER = logging.getLogger(__name__)


class TestExternalFreight:
    def test_external_freight_view(self, page, assert_snapshot):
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
        ), LOGGER.error(
            "External Freight option on menu is not highlighted or has changed"
        )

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
