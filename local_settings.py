DEBUG = True
ALLOWED_HOSTS = ['*']

from integration_utils.bitrix24.local_settings_class import LocalSettingsClass



APP_SETTINGS = LocalSettingsClass(
    portal_domain='b24-rdjb43.bitrix24.ru',
    app_domain='http://127.0.0.1:8000',
    app_name='myapp',
    salt='wefiewofioiI(IF(Eufrew8fju8ewfjhwkefjlewfjlJFKjewubhybfwybgybHBGYBGF',
    secret_key='wefewfkji4834gudrj.kjh237tgofhfjekewf.kjewkfjeiwfjeiwjfijewf',
    application_bitrix_client_id='local.68e3d4ce3fdc73.14471321',
    application_bitrix_client_secret='QY53qSaUzLCA9l2GarcwHA0Q01Nqp1GTKgQy2mEgxQ5xZx4GRP',
    application_index_path='/',
)

NGROK_URL = 'http://127.0.0.1:8000'

DOMAIN = "http://127.0.0.1:8000"


