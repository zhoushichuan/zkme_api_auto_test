
import json

import allure
import pytest

from api.widget.decrypt import decrypt
from api.widget.bindingaddress_reportmintstatus import bindingaddress_reportmintstatus
from api.widget.get_wg_token import access_token, wg_login
from common.handle_ini import get_conf
from common.block_chain.P_256_encrypt import encrypt_private_key,point_to_bytes
from common.handle_mysql import HandleMysql
from common.handle_mysql import HandleMysql

import binascii
class TestBindingaddress_reportmintstatus():
    @allure.title('发送mint状态')
    def test_correct_decrypt(self):
        #请求接口
        try:
            blockchainId = get_conf('blockchain', 'blockchainId')
            #只有14才需要用到该接口
            if blockchainId!=14:
                pass
            else:
                blockchainName=get_conf('blockchain', 'blockchainName')
                tokenId="11"

                res=bindingaddress_reportmintstatus(blockchainName,tokenId,"test")
                assert res['code'] == 80000000
        except Exception as e:
            raise

