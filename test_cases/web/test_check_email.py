import allure
import pytest

from common.handle_ini import get_conf
from common.handle_yaml import get_yaml_config
from common.http_utils import post_web, post_nest, post_wg


class TestCheckEmail():
    @allure.title('普通邮箱，可校验成功')
    @pytest.mark.parametrize('email',[get_conf('email','email1')])
    def test_valid_email_login_web(self,email):
        '''校验邮箱'''
        #请求数据
        data = {
            'email':email
        }
        #请求接口
        res = post_wg(get_yaml_config('widget', 'checkEmail'), data)
        #断言
        assert res['code']==80000000
    @allure.title('苹果邮箱，可校验成功')
    @pytest.mark.parametrize('email',[get_conf('email','email_apple')])
    def test_apple_email_login_web(self,email):
        '''苹果邮箱，可校验成功'''
        # 请求数据
        data = {
            'email': email
        }
        # 请求接口
        res = post_web(get_yaml_config('web', 'checkEmail'), data)
        # 断言
        assert res['code'] == 80000000
    @allure.title('google邮箱，可校验成功')
    @pytest.mark.parametrize('email',[get_conf('email','email_google')])
    def test_google_email_login_web(self,email):
        '''google邮箱，可校验成功'''
        # 请求数据
        data = {
            'email': email
        }
        # 请求接口
        res = post_web(get_yaml_config('web', 'checkEmail'), data)
        # 断言
        assert res['code'] == 80000000