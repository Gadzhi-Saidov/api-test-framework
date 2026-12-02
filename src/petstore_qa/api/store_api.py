import allure
import httpx

from petstore_qa.base import BaseApiClient
from petstore_qa.enums import Endpoint
from petstore_qa.models import Order


class StoreApi(BaseApiClient):
    @allure.step("Get store inventory")
    def get_inventory(self) -> httpx.Response:
        return self.request(Endpoint.GET_INVENTORY)

    @allure.step("Place an order")
    def place_order(self, order: Order | dict) -> httpx.Response:
        body = order.to_api() if isinstance(order, Order) else order
        return self.request(Endpoint.PLACE_ORDER, json_body=body)

    @allure.step("Get order {order_id}")
    def get_order(self, order_id: int | str) -> httpx.Response:
        return self.request(Endpoint.GET_ORDER, path_params={"orderId": order_id})

    @allure.step("Delete order {order_id}")
    def delete_order(self, order_id: int | str) -> httpx.Response:
        return self.request(Endpoint.DELETE_ORDER, path_params={"orderId": order_id})
