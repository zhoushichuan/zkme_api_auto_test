import allure
import pytest

from api.dashboard.log_in_dashboard import login_ds
from common.handle_ini import get_conf


class TestLoginDashboard():
    @allure.title('正确的账号密码，可登录dashboard')
    def test_login_dashboard(self):
        '''登录dashboard'''
        #登录
        r = login_ds()
        print('r',r)
        #断言
        assert r

    # @allure.title('正确的账号,错误的密码，不可登录dashboard')
    # @pytest.mark.parametrize('account,passwd',[get_conf('token','web_id_token'),])
    # def test_login_dashboard_err(self):
    #     '''登录dashboard'''
    #     #登录
    #     r = login_ds()
    #     print('r',r)
    #     #断言
    #     assert r



