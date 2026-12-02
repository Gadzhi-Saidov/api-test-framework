"""Every endpoint of the API in one place: method + path template.

The path template (not the formatted URL) is what the coverage tracker records,
so /pet/1 and /pet/2 count as the same endpoint, exactly like in the OpenAPI spec.
"""

from enum import Enum


class Endpoint(Enum):
    # pet
    ADD_PET = ("POST", "/pet")
    UPDATE_PET = ("PUT", "/pet")
    FIND_PETS_BY_STATUS = ("GET", "/pet/findByStatus")
    FIND_PETS_BY_TAGS = ("GET", "/pet/findByTags")
    GET_PET = ("GET", "/pet/{petId}")
    UPDATE_PET_WITH_FORM = ("POST", "/pet/{petId}")
    DELETE_PET = ("DELETE", "/pet/{petId}")
    UPLOAD_PET_IMAGE = ("POST", "/pet/{petId}/uploadImage")
    # store
    GET_INVENTORY = ("GET", "/store/inventory")
    PLACE_ORDER = ("POST", "/store/order")
    GET_ORDER = ("GET", "/store/order/{orderId}")
    DELETE_ORDER = ("DELETE", "/store/order/{orderId}")
    # user
    CREATE_USER = ("POST", "/user")
    CREATE_USERS_WITH_LIST = ("POST", "/user/createWithList")
    LOGIN = ("GET", "/user/login")
    LOGOUT = ("GET", "/user/logout")
    GET_USER = ("GET", "/user/{username}")
    UPDATE_USER = ("PUT", "/user/{username}")
    DELETE_USER = ("DELETE", "/user/{username}")

    @property
    def method(self) -> str:
        return self.value[0]

    @property
    def path(self) -> str:
        return self.value[1]

    def format(self, **path_params) -> str:
        return self.path.format(**path_params)
