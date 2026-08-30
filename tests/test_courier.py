import pytest
import requests
import allure

from utils import generate_courier_data
from urls import COURIER_URL, COURIER_LOGIN_URL


@pytest.fixture
def courier():
    payload = generate_courier_data()

    create_response = requests.post(COURIER_URL, json=payload)
    assert create_response.status_code == 201, "Не удалось создать курьера в фикстуре"

    login_response = requests.post(COURIER_LOGIN_URL, json={
        "login": payload["login"],
        "password": payload["password"]
    })
    assert login_response.status_code == 200, "Не удалось авторизоваться для получения ID курьера"
    courier_id = login_response.json().get("id")

    yield {
        "payload": payload,
        "id": courier_id
    }

    if courier_id:
        delete_url = f"{COURIER_URL}/{courier_id}"
        requests.delete(delete_url)


@allure.feature("Работа с курьерами")
@allure.story("Создание курьера")
class TestCourierCreation:

    @allure.title("Курьера можно успешно создать")
    def test_create_courier_success(self):
        payload = generate_courier_data()
        response = requests.post(COURIER_URL, json=payload)

        try:
            assert response.status_code == 201, f"Ожидался код 201, получен {response.status_code}"
            assert response.json() == {"ok": True}, f"Ожидался ответ {{'ok': True}}, получен {response.text}"
        finally:
            # Удаляем курьера, если он успешно создался
            if response.status_code == 201:
                login_resp = requests.post(COURIER_LOGIN_URL, json={
                    "login": payload["login"],
                    "password": payload["password"]
                })
                if login_resp.status_code == 200:
                    courier_id = login_resp.json().get("id")
                    if courier_id:
                        requests.delete(f"{COURIER_URL}/{courier_id}")

    @allure.title("Нельзя создать двух курьеров с одинаковым логином")
    def test_create_duplicate_courier_fails(self, courier):
        payload = courier["payload"]

        response2 = requests.post(COURIER_URL, json=payload)

        assert response2.status_code == 409, f"Ожидался код 409 при создании дубликата, получен {response2.status_code}"
        assert "Этот логин уже используется" in response2.text, f"Ожидалось сообщение об ошибке, получено: {response2.text}"


    @allure.title("Создание курьера не удается без обязательного поля: {missing_field}")
    @pytest.mark.parametrize("missing_field", ["login", "password"])
    def test_create_courier_missing_one_field_fails(self, missing_field):
        payload = generate_courier_data()
        del payload[missing_field]

        response = requests.post(COURIER_URL, json=payload)

        assert response.status_code == 400, f"Ожидался код 400 при отсутствии поля {missing_field}, получен {response.status_code}"
        assert "Недостаточно данных для создания учетной записи" in response.text, f"Ожидалось сообщение об ошибке, получено: {response.text}"

    @allure.title("Создание курьера не удается при пустом теле запроса")
    def test_create_courier_empty_payload_fails(self):
        payload = {}
        response = requests.post(COURIER_URL, json=payload)

        assert response.status_code == 400, f"Ожидался код 400 при пустом теле запроса, получен {response.status_code}"
        assert "Недостаточно данных для создания учетной записи" in response.text, f"Ожидалось сообщение об ошибке, получено: {response.text}"


@allure.feature("Работа с курьерами")
@allure.story("Авторизация курьера")
class TestCourierLogin:

    @allure.title("Курьер может успешно авторизоваться и получить id")
    def test_login_courier_success(self, courier):
        payload = courier["payload"]

        login_payload = {
            "login": payload["login"],
            "password": payload["password"]
        }

        response = requests.post(COURIER_LOGIN_URL, json=login_payload)

        assert response.status_code == 200, f"Ожидался код 200, получен {response.status_code}"
        response_json = response.json()
        assert "id" in response_json, f"Ожидался ключ 'id' в ответе, получен {response_json}"
        assert isinstance(response_json["id"], int), "Значение 'id' должно быть целым числом"

    @allure.title("Авторизация не удается при неверном пароле")
    def test_login_wrong_password_fails(self, courier):
        payload = courier["payload"]

        login_payload = {
            "login": payload["login"],
            "password": "wrong_password_123"
        }
        response = requests.post(COURIER_LOGIN_URL, json=login_payload)

        assert response.status_code == 404, f"Ожидался код 404 при неверном пароле, получен {response.status_code}"
        assert "Учетная запись не найдена" in response.text, f"Ожидалось сообщение об ошибке, получено: {response.text}"

    @allure.title("Авторизация не удается для несуществующего пользователя")
    def test_login_non_existent_user_fails(self):
        login_payload = {
            "login": "non_existent_login_999",
            "password": "some_password"
        }
        response = requests.post(COURIER_LOGIN_URL, json=login_payload)

        assert response.status_code == 404, f"Ожидался код 404 для несуществующего пользователя, получен {response.status_code}"
        assert "Учетная запись не найдена" in response.text, f"Ожидалось сообщение об ошибке, получено: {response.text}"

    @allure.title("Авторизация не удается без обязательного поля: {missing_field}")
    @pytest.mark.parametrize("missing_field", ["login", "password"])
    def test_login_missing_field_fails(self, courier, missing_field):
        payload = courier["payload"]

        login_payload = {
            "login": payload["login"],
            "password": payload["password"]
        }
        del login_payload[missing_field]

        response = requests.post(COURIER_LOGIN_URL, json=login_payload)

        assert response.status_code >= 400, f"Ожидался код ошибки при отсутствии поля {missing_field}, получен {response.status_code}"