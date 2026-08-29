import pytest
import requests
import allure

from urls import ORDER_URL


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

        assert response.status_code == 201, (
            f"Сценарий '{scenario_name}': ожидался код 201, получен {response.status_code}. "
            f"Ответ сервера: {response.text}"
        )

        response_json = response.json()
        assert "track" in response_json, (
            f"Сценарий '{scenario_name}': в ответе отсутствует ключ 'track'. "
            f"Получен ответ: {response_json}"
        )

        assert isinstance(response_json["track"], int), (
            f"Сценарий '{scenario_name}': значение 'track' должно быть целым числом, "
            f"получено: {type(response_json['track'])}"
        )


@allure.feature("Работа с заказами")
class TestOrderList:

    @allure.title("Проверка: тело ответа содержит список заказов")
    def test_get_orders_list_returns_list(self):
        response = requests.get(ORDER_URL)

        assert response.status_code == 200, f"Ожидался код 200, получен {response.status_code}"

        response_json = response.json()
        assert isinstance(response_json, dict), "Ожидался объект (словарь) в качестве корня ответа"
        assert "orders" in response_json, "В ответе отсутствует ключ 'orders'"

        orders_list = response_json["orders"]
        assert isinstance(orders_list, list), f"Ожидался список в ключе 'orders', получен тип {type(orders_list)}"