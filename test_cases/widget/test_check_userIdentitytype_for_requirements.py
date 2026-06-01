import json

import allure
import pytest

from api.widget.decrypt import decrypt
from api.widget.check_userIdentitytype_for_requirements import userIdentitytype_for_requirements
from api.widget.get_wg_token import access_token, wg_login
from common.handle_ini import get_conf
from common.block_chain.P_256_encrypt import encrypt_private_key,point_to_bytes
from common.handle_mysql import HandleMysql
from common.handle_mysql import HandleMysql

import binascii



class TestBindingaddress_reportmintstatus():

    @allure.title('发送公钥进行解密')
    def test_correct_decrypt(self):
        #请求接口
        try:

            # insert_cmd="SELECT decrypt FROM `app_user_ipfs_hash_decrypt_backup` where zkme_id='mzyqpjcsryghhnl'"
            # try:
            #     handle_mysql=HandleMysql("test","zkme")
            # except Exception as e:
            #     print(e)
            # handle_mysql.conn_mysql()
            # sql_res=handle_mysql.query_sql(insert_cmd)
            # print(sql_res)
            # print(type(sql_res))
            #handle_mysql.close_mysql()

            res = userIdentitytype_for_requirements()

            assert res['code'] == 80000000
        except Exception as e:
            print(e)
            raise

