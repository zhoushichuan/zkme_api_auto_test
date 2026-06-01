
import json

import allure
import pytest

from api.widget.decrypt import decrypt
from api.widget.check_country import check_country
from api.widget.get_wg_token import access_token, wg_login
from common.handle_ini import get_conf
from common.block_chain.P_256_encrypt import encrypt_private_key,point_to_bytes
from common.handle_mysql import HandleMysql


import binascii



class TestCheck_country():
    @allure.title('检查国家信息')
    def test_correct_check_country(self):
        #请求接口
        try:
            res = check_country()
            assert res['code'] == 80000000
            assert res['data']['amlStatus']== True
        except Exception as e:
            print(e)
            raise

