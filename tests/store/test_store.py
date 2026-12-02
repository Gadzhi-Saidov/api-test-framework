import allure
import pytest
from allure import severity_level as S

from petstore_qa.assertions import check
from petstore_qa.enums import OrderStatus
from petstore_qa.fake import factory
from petstore_qa.models import Inventory, Order

pytestmark = [pytest.mark.store, allure.epic("Petstore API"), allure.feature("Store"), allure.tag("api", "store")]


@pytest.fixture
def placed_order(api, created_pet):
    order = factory.order(created_pet.id)
    check.status_code(api.store.place_order(order), 200)
    yield order
    api.store.delete_order(order.id)


@pytest.mark.smoke
@allure.story("[GET] /store/inventory")
@allure.title("Base positive check: store inventory")
@allure.severity(S.CRITICAL)
@allure.description("Inventory is a map 'status -> count' with non-negative integer counts.")
def test_inventory(api):
    response = api.store.get_inventory()

    check.status_code(response, 200)
    inventory = check.model(response, Inventory)
    with allure.step("Check all counts are >= 0"):
        assert all(count >= 0 for count in inventory.root.values()), inventory.root


@pytest.mark.smoke
@allure.story("[POST] /store/order")
@allure.title("Base positive check: place an order")
@allure.severity(S.BLOCKER)
@allure.description("An order for an existing pet is placed: 200 and the body echoes the request.")
def test_place_order(api, created_pet):
    order = factory.order(created_pet.id)

    response = api.store.place_order(order)

    check.status_code(response, 200)
    check.fields(check.model(response, Order), order, exclude={"ship_date"})
    api.store.delete_order(order.id)


@pytest.mark.parametrize("status", list(OrderStatus), ids=str)
@allure.story("[POST] /store/order")
@allure.title("Order can be placed with status {status}")
@allure.severity(S.NORMAL)
@allure.description("Every value of the order status enum is accepted.")
def test_place_order_each_status(api, created_pet, status):
    order = factory.order(created_pet.id, status=status)

    response = api.store.place_order(order)

    check.status_code(response, 200)
    check.equal(check.model(response, Order).status, status, "status")
    api.store.delete_order(order.id)


@allure.story("[GET] /store/order/{orderId}")
@allure.title("Base positive check: get order by id")
@allure.severity(S.CRITICAL)
@allure.description("A placed order is returned by id with the same pet, quantity and status.")
def test_get_order(api, placed_order):
    response = api.store.get_order(placed_order.id)

    check.status_code(response, 200)
    check.fields(check.model(response, Order), placed_order, exclude={"ship_date"})


@allure.story("[GET] /store/order/{orderId}")
@allure.title("Unknown order id returns 404")
@allure.severity(S.NORMAL)
@allure.description("An order that does not exist is not found.")
def test_get_unknown_order(api):
    response = api.store.get_order(factory.unique_id())

    check.status_code(response, 404)


@allure.story("[DELETE] /store/order/{orderId}")
@allure.title("Base positive check: delete an order")
@allure.severity(S.CRITICAL)
@allure.description("A deleted order is gone: the next GET returns 404.")
def test_delete_order(api, created_pet):
    order = factory.order(created_pet.id)
    check.status_code(api.store.place_order(order), 200)

    response = api.store.delete_order(order.id)

    check.status_code(response, 200)
    check.status_code(api.store.get_order(order.id), 404)


@allure.story("[DELETE] /store/order/{orderId}")
@allure.title("Invalid order id on delete returns 400")
@allure.severity(S.MINOR)
@allure.description("orderId must be an integer.")
def test_delete_order_invalid_id(api):
    response = api.store.delete_order("abc")

    check.status_code(response, 400)
