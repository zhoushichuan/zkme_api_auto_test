import allure
import pytest

from api.widget.get_kyclist import getKycList
from api.widget.get_wg_token import access_token, wg_login
from common.handle_ini import get_conf


class TestgetKycList():
    @allure.title('获取用户kyc配置')
    def test_correct_kyc_list(self):

        #请求接口
        try:
            res = getKycList()
            assert res['code'] == 80000000
        except Exception as e:
            print(e)
            raise


