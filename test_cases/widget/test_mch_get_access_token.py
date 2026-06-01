import allure
import pytest

from api.widget.get_access_token import get_access_token
from api.widget.get_wg_token import wg_login, access_token, get_wg_login_token_by_email
from common.handle_ini import get_conf


class TestMchGetAccessToken():
    @allure.title('项目方获取access token成功')
    # @pytest.mark.parametrize()
    def test_incorrect_api_key_get_access_token(self):
        access_token = get_access_token()
        #断言
        assert access_token.get('code')==80000000
        assert access_token['data'].get('accessToken') != '','字符串不应为空'

    @allure.title('项目方获取access token失败')
    @pytest.mark.parametrize('api_key',['YOUR_API_KEY'])
    def test_correct_api_key_get_access_token(self,api_key):
        access_token = get_access_token(api_key)
        # 断言
        assert access_token.get('code') == 81000014
        assert access_token['data'] == None, '字符串不应为空'


