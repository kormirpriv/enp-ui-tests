from pages.login_page import *
import logging
import pytest
from tests.conftest import browser

LOGGER = logging.getLogger(__name__)


class TestsLogin:

    @pytest.mark.test_case_id("14006")
    def test_login(self, browser, url, username, password):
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
        # logging.info(f"test_login")

        page_ = browser.new_page()
        page_.goto(url)
        login_page = LoginPage(page_)

        login_page.login("username", "password")

        page_.wait_for_timeout(5000)

        assert page_.get_by_text(
            "We can't seem to find your"
        ).is_visible(), "Login failed message not found"

        login_page.login(username, password)

        page_.wait_for_timeout(20000)

        i = 0
        while (
            page_.locator('[class="loading MuiBox-root css-0"]').is_visible()
            and i != 20
        ):
            page_.wait_for_timeout(3000)
            i += 1

        assert (
            not page_.get_by_text("We can't seem to find your").is_visible()
            and page_.get_by_test_id("truck-list-container").is_visible()
        ), "User not logged in"
        page_.wait_for_timeout(5000)
