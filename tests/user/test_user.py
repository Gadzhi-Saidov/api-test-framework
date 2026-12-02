import allure
import pytest
from allure import severity_level as S

from petstore_qa.assertions import check
from petstore_qa.fake import factory
from petstore_qa.models import User

pytestmark = [pytest.mark.user, allure.epic("Petstore API"), allure.feature("User"), allure.tag("api", "user")]


@pytest.mark.smoke
@allure.story("[POST] /user")
@allure.title("Base positive check: create a user")
@allure.severity(S.BLOCKER)
@allure.description("A valid user is created and can be read back by username.")
def test_create_user(api):
    user = factory.user()

    response = api.user.create_user(user)

    check.status_code(response, 200)
    check.fields(check.model(api.user.get_user(user.username), User), user)
    api.user.delete_user(user.username)


@allure.story("[POST] /user/createWithList")
@allure.title("Base positive check: create users with a list")
@allure.severity(S.NORMAL)
@allure.description("All users from the list are created in one request.")
def test_create_users_with_list(api):
    users = [factory.user() for _ in range(3)]

    response = api.user.create_with_list(users)

    check.status_code(response, 200)
    for user in users:
        check.status_code(api.user.get_user(user.username), 200)
        api.user.delete_user(user.username)


@allure.story("[GET] /user/{username}")
@allure.title("Base positive check: get user by username")
@allure.severity(S.CRITICAL)
@allure.description("The user is returned with 200 and matches the User contract.")
def test_get_user(api, created_user):
    response = api.user.get_user(created_user.username)

    check.status_code(response, 200)
    check.equal(check.model(response, User).email, created_user.email, "email")


@allure.story("[GET] /user/{username}")
@allure.title("Unknown username returns 404")
@allure.severity(S.NORMAL)
@allure.description("A user that does not exist is not found.")
def test_get_unknown_user(api):
    response = api.user.get_user(f"nobody_{factory.unique_id()}")

    check.status_code(response, 404)


@allure.story("[PUT] /user/{username}")
@allure.title("Base positive check: update a user")
@allure.severity(S.CRITICAL)
@allure.description("Changed fields are persisted.")
def test_update_user(api, created_user):
    updated = created_user.model_copy(update={"first_name": "Updated", "email": "updated@example.com"})

    response = api.user.update_user(created_user.username, updated)

    check.status_code(response, 200)
    check.fields(check.model(api.user.get_user(created_user.username), User), updated)


@allure.story("[DELETE] /user/{username}")
@allure.title("Base positive check: delete a user")
@allure.severity(S.CRITICAL)
@allure.description("A deleted user is gone: the next GET returns 404.")
def test_delete_user(api):
    user = factory.user()
    check.status_code(api.user.create_user(user), 200)

    response = api.user.delete_user(user.username)

    check.status_code(response, 200)
    check.status_code(api.user.get_user(user.username), 404)


@pytest.mark.xfail(
    strict=True,
    reason="BUG: DELETE /user/{username} returns 200 for an unknown user, the spec documents 404",
)
@allure.story("[DELETE] /user/{username}")
@allure.title("Deleting an unknown user returns 404")
@allure.severity(S.MINOR)
@allure.tag("known-bug")
@allure.description(
    "Spec: 404 'User not found'. Actual: 200 with an empty body, so a client cannot tell "
    "a successful delete from a typo in the username. Strict xfail: the test turns red once it is fixed."
)
def test_delete_unknown_user(api):
    response = api.user.delete_user(f"nobody_{factory.unique_id()}")

    check.status_code(response, 404)
