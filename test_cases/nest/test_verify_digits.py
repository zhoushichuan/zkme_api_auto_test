import random

import allure
import pytest

from api.widget.get_wg_token import send_digits, verify_Digits
from common.handle_redis import read_redis, del_redis_key
from common.handle_ini import get_conf


class TestVerifyDigits():
    @allure.title('正确验证码可通过校验')
    @pytest.mark.parametrize('email',[get_conf('email','email1')])
    def test_correct_verify_digits(self,email):
        '''校验邮箱验证码'''
        digit = read_redis(2, 'VERIFY_DIGITS_'+email)
        if digit is None:
            # 重新发送验证码
            res = send_digits(email)
            if res['code'] == 80000000:
                # 读取最新的验证码
                digit = read_redis(2, 'VERIFY_DIGITS_'+email)
                res = verify_Digits(email,digit)
                # 断言
                assert res['code'] == 80000000
        else:
            res = verify_Digits(email, digit)
            # 断言
            assert res['code'] == 80000000

    @allure.title('错误验证码不可通过校验')
    @pytest.mark.parametrize('email', [get_conf('email', 'email1')])
    def test_wrong_verify_digits(self, email):
        '''校验邮箱验证码'''
        digits = ['000000','111111','123456','asdfg']
        digit = random.choice(digits)
        # 请求数据
        res = verify_Digits(email, digit)
        # 断言
        assert res['code'] != 80000000

    @allure.title('过期验证码不可通过校验')
    @pytest.mark.parametrize('email', [get_conf('email', 'email1')])
    def test_invalid_verify_digits(self, email):
        '''校验邮箱验证码'''
        digit = read_redis(2, 'VERIFY_DIGITS_'+email)
        if digit is None:
            # 重新发送验证码
            res = send_digits(email)
            if res['code'] == 80000000:
                #读取最新的验证码
                digit = read_redis(2, 'VERIFY_DIGITS_'+email)
                #删除redis的验证码
                del_redis_key(2, email)
                # 请求接口
                res = verify_Digits(email, digit)
                # 断言
                assert res['code'] != 80000000
        else:
            #删除验证码
            del_redis_key(2, email)
            # 请求接口
            res = verify_Digits(email, digit)
            # 断言
            assert res['code'] != 80000000

