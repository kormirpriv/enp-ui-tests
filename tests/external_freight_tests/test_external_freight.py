from pages.external_freight_page import *
import logging
import pytest

LOGGER = logging.getLogger(__name__)


class TestExternalFreight:

    @pytest.mark.test_case_id("15278")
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

        assert external_freight.external_freight().is_visible(), "External Freight button on menu is not visible"

        assert external_freight.side_menu_bar().is_visible(), LOGGER.error(
            "Side menu bar is not visible"
        )

        assert external_freight.external_freight_summary().is_visible(), LOGGER.error(
            "External freight summary is not visible"
        )
        page.wait_for_timeout(10000)
        locations = external_freight.freight_locations()
        if len(locations) == 0:
            assert len(external_freight.location_clusters()) > 0, "There is no external freight shipments on the map."

