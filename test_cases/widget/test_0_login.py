import allure
import pytest

from api.widget.get_wg_token import wg_login, access_token, get_wg_login_token_by_email
from common.handle_ini import get_conf


class TestLogin():
    @allure.title('正确的邮箱，可正常登录widget')
    def test_right_token_login_widget(self):
        '''正确的token登录zkme-web'''
        email = get_conf('email','email1')
        #登录
        token = get_wg_login_token_by_email(email)
        #断言
        assert token
    @allure.title('无效的token,无法登录widget')
    @pytest.mark.parametrize('idToken',[get_conf('token','web_id_token')])
    def test_wrong_token_login_widget(self,idToken):
        '''错误的token登录zkme-web'''
        # 获取acc token
        acc_token = access_token()
        #调用登录接口
        idToken = idToken+'a'
        r = wg_login(idToken,acc_token)
        print('响应==>',r)
        data = r['data']
        #断言
        assert r['code'] != 80000000
        assert not data

