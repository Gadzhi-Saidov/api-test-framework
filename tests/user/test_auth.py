import allure
import pytest
from allure import severity_level as S

from petstore_qa.assertions import check

pytestmark = [pytest.mark.user, allure.epic("Petstore API"), allure.feature("Auth"), allure.tag("api", "auth")]


@pytest.mark.smoke
@allure.story("[GET] /user/login")
@allure.title("Base positive check: log in")
@allure.severity(S.BLOCKER)
@allure.description("Valid credentials return 200, a session message and rate-limit headers from the spec.")
def test_login(api, created_user):
    response = api.user.login(created_user.username, created_user.password)

    check.status_code(response, 200)
    with allure.step("Check the body is a session message"):
        assert "session" in response.text.lower(), response.text
    with allure.step("Check X-Expires-After and X-Rate-Limit headers"):
        assert "x-expires-after" in response.headers
        assert "x-rate-limit" in response.headers


@allure.story("[GET] /user/logout")
@allure.title("Base positive check: log out")
@allure.severity(S.NORMAL)
@allure.description("Logout of the current session returns 200.")
def test_logout(api, created_user):
    api.user.login(created_user.username, created_user.password)

    response = api.user.logout()

    check.status_code(response, 200)
