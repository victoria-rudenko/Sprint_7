import pytest
import requests
import allure

from utils import generate_courier_data
from urls import COURIER_URL, COURIER_LOGIN_URL
from constants import (
    HTTP_200_OK, HTTP_201_CREATED, HTTP_400_BAD_REQUEST, HTTP_404_NOT_FOUND, HTTP_409_CONFLICT,
    RESPONSE_OK_JSON, RESPONSE_ID_KEY,
    API_ERR_LOGIN_ALREADY_EXISTS, API_ERR_INSUFFICIENT_DATA, API_ERR_ACCOUNT_NOT_FOUND,
    MSG_FIXTURE_CREATE_FAILED, MSG_FIXTURE_LOGIN_FAILED,
    MSG_STATUS_MISMATCH, MSG_RESPONSE_MISMATCH, MSG_ERROR_TEXT_MISMATCH,
    MSG_ID_KEY_MISSING, MSG_ID_NOT_INT, MSG_EXPECTED_ERROR_CODE
)


@pytest.fixture
def courier():
    payload = generate_courier_data()

    create_response = requests.post(COURIER_URL, json=payload)
    assert create_response.status_code == HTTP_201_CREATED, MSG_FIXTURE_CREATE_FAILED

    login_response = requests.post(COURIER_LOGIN_URL, json={
        "login": payload["login"],
        "password": payload["password"]
    })
    assert login_response.status_code == HTTP_200_OK, MSG_FIXTURE_LOGIN_FAILED
    courier_id = login_response.json().get(RESPONSE_ID_KEY)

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
            assert response.status_code == HTTP_201_CREATED, MSG_STATUS_MISMATCH.format(HTTP_201_CREATED, response.status_code)
            assert response.json() == RESPONSE_OK_JSON, MSG_RESPONSE_MISMATCH.format(RESPONSE_OK_JSON, response.text)
        finally:
            if response.status_code == HTTP_201_CREATED:
                login_resp = requests.post(COURIER_LOGIN_URL, json={
                    "login": payload["login"],
                    "password": payload["password"]
                })
                if login_resp.status_code == HTTP_200_OK:
                    courier_id = login_resp.json().get(RESPONSE_ID_KEY)
                    if courier_id:
                        requests.delete(f"{COURIER_URL}/{courier_id}")

    @allure.title("Нельзя создать двух курьеров с одинаковым логином")
    def test_create_duplicate_courier_fails(self, courier):
        payload = courier["payload"]
        response2 = requests.post(COURIER_URL, json=payload)

        assert response2.status_code == HTTP_409_CONFLICT, MSG_STATUS_MISMATCH.format(HTTP_409_CONFLICT, response2.status_code)
        assert API_ERR_LOGIN_ALREADY_EXISTS in response2.text, MSG_ERROR_TEXT_MISMATCH.format(response2.text)

    @allure.title("Создание курьера не удается без обязательного поля: {missing_field}")
    @pytest.mark.parametrize("missing_field", ["login", "password"])
    def test_create_courier_missing_one_field_fails(self, missing_field):
        payload = generate_courier_data()
        del payload[missing_field]

        response = requests.post(COURIER_URL, json=payload)

        assert response.status_code == HTTP_400_BAD_REQUEST, MSG_STATUS_MISMATCH.format(HTTP_400_BAD_REQUEST, response.status_code)
        assert API_ERR_INSUFFICIENT_DATA in response.text, MSG_ERROR_TEXT_MISMATCH.format(response.text)

    @allure.title("Создание курьера не удается при пустом теле запроса")
    def test_create_courier_empty_payload_fails(self):
        payload = {}
        response = requests.post(COURIER_URL, json=payload)

        assert response.status_code == HTTP_400_BAD_REQUEST, MSG_STATUS_MISMATCH.format(HTTP_400_BAD_REQUEST, response.status_code)
        assert API_ERR_INSUFFICIENT_DATA in response.text, MSG_ERROR_TEXT_MISMATCH.format(response.text)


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

        assert response.status_code == HTTP_200_OK, MSG_STATUS_MISMATCH.format(HTTP_200_OK, response.status_code)
        response_json = response.json()
        assert RESPONSE_ID_KEY in response_json, MSG_ID_KEY_MISSING.format(response_json)
        assert isinstance(response_json[RESPONSE_ID_KEY], int), MSG_ID_NOT_INT

    @allure.title("Авторизация не удается при неверном пароле")
    def test_login_wrong_password_fails(self, courier):
        payload = courier["payload"]
        login_payload = {
            "login": payload["login"],
            "password": "wrong_password_123"
        }
        response = requests.post(COURIER_LOGIN_URL, json=login_payload)

        assert response.status_code == HTTP_404_NOT_FOUND, MSG_STATUS_MISMATCH.format(HTTP_404_NOT_FOUND, response.status_code)
        assert API_ERR_ACCOUNT_NOT_FOUND in response.text, MSG_ERROR_TEXT_MISMATCH.format(response.text)

    @allure.title("Авторизация не удается для несуществующего пользователя")
    def test_login_non_existent_user_fails(self):
        login_payload = {
            "login": "non_existent_login_999",
            "password": "some_password"
        }
        response = requests.post(COURIER_LOGIN_URL, json=login_payload)

        assert response.status_code == HTTP_404_NOT_FOUND, MSG_STATUS_MISMATCH.format(HTTP_404_NOT_FOUND, response.status_code)
        assert API_ERR_ACCOUNT_NOT_FOUND in response.text, MSG_ERROR_TEXT_MISMATCH.format(response.text)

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

        assert response.status_code >= HTTP_400_BAD_REQUEST, MSG_EXPECTED_ERROR_CODE.format(missing_field, response.status_code)