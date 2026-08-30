HTTP_200_OK = 200
HTTP_201_CREATED = 201
HTTP_400_BAD_REQUEST = 400
HTTP_404_NOT_FOUND = 404
HTTP_409_CONFLICT = 409

RESPONSE_OK_JSON = {"ok": True}
RESPONSE_ID_KEY = "id"
RESPONSE_TRACK_KEY = "track"
RESPONSE_ORDERS_KEY = "orders"

API_ERR_LOGIN_ALREADY_EXISTS = "Этот логин уже используется"
API_ERR_INSUFFICIENT_DATA = "Недостаточно данных для создания учетной записи"
API_ERR_ACCOUNT_NOT_FOUND = "Учетная запись не найдена"

MSG_FIXTURE_CREATE_FAILED = "Не удалось создать курьера в фикстуре"
MSG_FIXTURE_LOGIN_FAILED = "Не удалось авторизоваться для получения ID курьера"

MSG_STATUS_MISMATCH = "Ожидался код {}, получен {}"
MSG_RESPONSE_MISMATCH = "Ожидался ответ {}, получен {}"
MSG_ERROR_TEXT_MISMATCH = "Ожидалось сообщение об ошибке, получено: {}"
MSG_ID_KEY_MISSING = "Ожидался ключ 'id' в ответе, получен {}"
MSG_ID_NOT_INT = "Значение 'id' должно быть целым числом"
MSG_EXPECTED_ERROR_CODE = "Ожидался код ошибки при отсутствии поля {}, получен {}"
MSG_ORDER_CREATE_STATUS_MISMATCH = "Сценарий '{}': ожидался код {}, получен {}. Ответ сервера: {}"
MSG_ORDER_CREATE_MISSING_TRACK = "Сценарий '{}': в ответе отсутствует ключ '{}'. Получен ответ: {}"
MSG_ORDER_CREATE_TRACK_NOT_INT = "Сценарий '{}': значение '{}' должно быть целым числом, получено: {}"
MSG_ORDER_LIST_STATUS_MISMATCH = "Ожидался код {}, получен {}"
MSG_ORDER_LIST_NOT_DICT = "Ожидался объект (словарь) в качестве корня ответа"
MSG_ORDER_LIST_MISSING_ORDERS = "В ответе отсутствует ключ '{}'"
MSG_ORDER_LIST_NOT_LIST = "Ожидался список в ключе '{}', получен тип {}"