import pytest
from tests.devops_test_integration import automation_test
from azure.identity import ClientSecretCredential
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
    parser.addoption("--service-url", action="store", help="Url to resource")
    parser.addoption("--client-id", action="store", help="client id for devops access")
    parser.addoption("--tenant-id", action="store", help="tenant id for devops access")
    parser.addoption("--client-secret", action="store", help="client secret for devops access")
    parser.addoption("--client-scope", action="store", help="scope for devops access")
    parser.addoption("--update-azure", action="store_true", help="Show custom test case ID messages")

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

@pytest.fixture
def service_url(request):
    return request.config.getoption("--service-url")

@pytest.fixture
def client_id(request):
    return request.config.getoption("--client-id")

@pytest.fixture
def tenant_id(request):
    return request.config.getoption("--tenant-id")

@pytest.fixture
def client_secret(request):
    return request.config.getoption("--client-secret")

@pytest.fixture
def client_scope(request):
    return request.config.getoption("--client-scope")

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

def pytest_configure(config):
    if not hasattr(config, 'workerinput'):
        config.testcase_results = []

@pytest.fixture(scope="session")
def azure_credential(client_id, tenant_id, client_secret):
    return ClientSecretCredential(tenant_id, client_id, client_secret)

def access_token_DO(tenant_id, client_id, client_secret, client_scope) -> str:
    credential = ClientSecretCredential(tenant_id, client_id, client_secret)
    access_token = credential.get_token(client_scope).token
    return access_token

def auth_headers_DO(access_token: str):
    headers = {
        'Authorization': f'Bearer {access_token}',
        'Content-Type': 'application/json',      
    }
    return headers

@pytest.hookimpl(hookwrapper=True)
def pytest_runtest_makereport(item, call):
    outcome = yield
    report = outcome.get_result()
    
    if report.when == 'call':
        test_id_markers = [mark.args[0] for mark in item.iter_markers(name="test_case_id")]
        test_case_id = test_id_markers[0] if test_id_markers else None
        result = {
            "test_name": item.name,
            "test_case_id": test_case_id,
            "outcome": report.outcome,  # 'passed', 'failed', 'skipped'
        }
        
        if not hasattr(item.session.config, 'testcase_results'):
            item.session.config.testcase_results = []
        item.session.config.testcase_results.append(result)

@pytest.hookimpl(trylast=True)
def pytest_sessionfinish(session, exitstatus):
    if session.config.getoption("--update-azure"):
        results = session.config.testcase_results
        with open('test_results.txt', 'w') as f:
            for result in results:
                f.write(f"Test Name: {result['test_name']}, Test Case ID: {result['test_case_id']}, Outcome: {result['outcome']}\n")
        plan_id = 14321  # Change the plan ID as required
        url = session.config.getoption("--service-url")
        tenant_id = session.config.getoption("--tenant-id")
        client_id = session.config.getoption("--client-id")
        client_secret = session.config.getoption("--client-secret")
        client_scope = session.config.getoption("--client-scope")
        access_token = access_token_DO(tenant_id, client_id, client_secret, client_scope)
        headers = auth_headers_DO(access_token)
        automation_test.run_test(headers=headers, urls=url, plan_id=plan_id, multithreading=False)