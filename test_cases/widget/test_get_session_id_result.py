import allure
import pytest

from api.widget.get_qr_code import get_qr_token, get_qr_status
from api.widget.get_session_id_result import get_session_id_result
from api.widget.get_user_info import get_user_info
from api.widget.upload_AML import upload_aml
from common.handle_yaml import get_yaml_config
from common.http_utils import post_wg
from api.widget.get_session_id import get_session_id

class TestGetSessionIdResult():

    @allure.title('获取活体检查结果')
    def test_get_session_id_result(self):
        res = get_session_id()
        session_id = res['data']['data']['SessionId']
        #请求接口
        r = get_session_id_result(session_id)
        #断言
        assert r['code'] == 80000000
        assert r['data']['data']['sessionId'] == session_id


