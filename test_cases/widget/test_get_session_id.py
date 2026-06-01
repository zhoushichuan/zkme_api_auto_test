import allure
import pytest

from api.widget.get_qr_code import get_qr_token, get_qr_status
from api.widget.get_session_id import get_session_id
from api.widget.get_user_info import get_user_info
from api.widget.upload_AML import upload_aml
from common.handle_yaml import get_yaml_config
from common.http_utils import post_wg


class TestGetSessionId():
    @allure.title('验证登录活体检查服务')
    def test_get_session_id(self):
        #请求接口
        r = get_session_id()
        assert r['code'] == 80000000
        assert r['msg'] == 'success'


