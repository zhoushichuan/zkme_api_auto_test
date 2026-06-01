import pytest

from api.web.get_user_info import get_user_info
from api.web.get_web_token import web_login, get_web_login_token
from common.handle_ini import get_conf


class TestGetUserInfo():
    '''test获取用户信息接口'''
    @pytest.mark.parametrize('token',[get_conf('token','web_token')])
    def test_get_user_info(self,token):
        #请求接口
        res = get_user_info(token)
        if res['code'] != 80000000:
            #请求登录接口获取token
            get_token = get_web_login_token(get_conf('email','email1'))
            #请求接口
            res = get_user_info(get_token)
            assert res['code'] == 80000000
        else:
            assert res['code'] == 80000000




