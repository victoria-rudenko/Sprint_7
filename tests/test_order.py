import pytest
import requests
import allure

from urls import ORDER_URL
from constants import (
    HTTP_200_OK, HTTP_201_CREATED,
    RESPONSE_TRACK_KEY, RESPONSE_ORDERS_KEY,
    MSG_ORDER_CREATE_STATUS_MISMATCH, MSG_ORDER_CREATE_MISSING_TRACK, MSG_ORDER_CREATE_TRACK_NOT_INT,
    MSG_ORDER_LIST_STATUS_MISMATCH, MSG_ORDER_LIST_NOT_DICT, MSG_ORDER_LIST_MISSING_ORDERS, MSG_ORDER_LIST_NOT_LIST
)


@allure.feature("Работа с заказами")
class TestOrderCreation:

    @allure.title("Создание заказа: {scenario_name}")
    @pytest.mark.parametrize("color, scenario_name", [
        (["BLACK"], "указан только BLACK"),
        (["GREY"], "указан только GREY"),
        (["BLACK", "GREY"], "указаны оба цвета"),
        (None, "цвет не указан совсем")
    ])
    def test_create_order_with_color_variations(self, color, scenario_name):
        if color is None:
            payload = {}
        else:
            payload = {"color": color}

        response = requests.post(ORDER_URL, json=payload)

        assert response.status_code == HTTP_201_CREATED, MSG_ORDER_CREATE_STATUS_MISMATCH.format(
            scenario_name, HTTP_201_CREATED, response.status_code, response.text
        )

        response_json = response.json()

        assert RESPONSE_TRACK_KEY in response_json, MSG_ORDER_CREATE_MISSING_TRACK.format(
            scenario_name, RESPONSE_TRACK_KEY, response_json
        )

        assert isinstance(response_json[RESPONSE_TRACK_KEY], int), MSG_ORDER_CREATE_TRACK_NOT_INT.format(
            scenario_name, RESPONSE_TRACK_KEY, type(response_json[RESPONSE_TRACK_KEY])
        )


@allure.feature("Работа с заказами")
class TestOrderList:

    @allure.title("Проверка: тело ответа содержит список заказов")
    def test_get_orders_list_returns_list(self):
        response = requests.get(ORDER_URL)

        assert response.status_code == HTTP_200_OK, MSG_ORDER_LIST_STATUS_MISMATCH.format(
            HTTP_200_OK, response.status_code
        )

        response_json = response.json()

        assert isinstance(response_json, dict), MSG_ORDER_LIST_NOT_DICT

        assert RESPONSE_ORDERS_KEY in response_json, MSG_ORDER_LIST_MISSING_ORDERS.format(RESPONSE_ORDERS_KEY)

        orders_list = response_json[RESPONSE_ORDERS_KEY]
        assert isinstance(orders_list, list), MSG_ORDER_LIST_NOT_LIST.format(
            RESPONSE_ORDERS_KEY, type(orders_list)
        )