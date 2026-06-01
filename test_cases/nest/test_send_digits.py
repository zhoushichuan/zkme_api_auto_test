import allure
import pytest

from api.widget.get_wg_token import send_digits
from common.handle_ini import get_conf


class TestSendDigits():
    @allure.title('校验通过的邮箱，可发送验证码成功')
    @pytest.mark.parametrize('email',[get_conf('email','email1')])
    def test_send_digits(self,email):
        '''发送验证码'''
        #请求接口
        res = send_digits(email)
        #断言
        assert res['code']==80000000
    # @allure.title('60s倒计时结束后，再次发送验证码')
    # @pytest.mark.parametrize('email',[get_conf('email','email1')])
    # def test_again_send_digits(self,email):
    #     '''60s后再次请求'''
    #     #强制等待60s
    #     time.sleep(61)
    #     #请求接口
    #     res = send_digits(email)
    #     # 断言
    #     assert res['code'] == 80000000


