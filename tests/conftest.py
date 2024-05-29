import pytest
from playwright.sync_api import Page, sync_playwright


def pytest_addoption(parser):
    parser.addoption(
        "--env",
        action="store",
        help="Is UI run on [test, env] environment or from container",
    )
    parser.addoption("--username", action="store", help="Username")
    parser.addoption("--password", action="store", help="Password")
    parser.addoption("--url", action="store", help="Url to resource")


@pytest.fixture
def env(request):
    return request.config.getoption("--env")


@pytest.fixture
def username(request):
    return request.config.getoption("--username")


@pytest.fixture
def password(request):
    return request.config.getoption("--password")


@pytest.fixture
def url(request):
    return request.config.getoption("--url")


@pytest.fixture(scope="function")
def browser():
    with sync_playwright() as p:
        browser = p.chromium.launch(headless=True)
        yield browser
        browser.close()


@pytest.fixture
def page(browser, env, username, password, url):
    if env == "True":
        page = browser.new_page()
        page.goto(url)
        page.get_by_placeholder("Email Address").click()
        page.get_by_placeholder("Email Address").fill(username)
        page.get_by_placeholder("Password").click()
        page.get_by_placeholder("Password").fill(password)
        page.get_by_role("button", name="Sign in").click()

        i = 0
        while page.get_by_test_id("loading-in-progress_popup").is_visible() and i < 20:
            page.wait_for_timeout(3000)
            i += 1
        yield page
        page.close()
    else:
        page = browser.new_page()
        page.goto(url)
        yield page
        page.close()
