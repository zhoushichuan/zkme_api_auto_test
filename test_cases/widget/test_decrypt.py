import json

import allure
import pytest

from api.widget.decrypt import decrypt
from api.widget.get_threshold_key import get_threshold_key
from api.widget.get_wg_token import access_token, wg_login
from common.handle_ini import get_conf
from common.block_chain.P_256_encrypt import encrypt_private_key,point_to_bytes
from common.handle_mysql import HandleMysql
from common.handle_mysql import HandleMysql

import binascii



class TestDecrypt():
    @allure.title('发送正常公钥进行解密，解密成功')
    @pytest.mark.skip(reason='用例调试当中')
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

            PublicKey = encrypt_private_key()['PublicKey']
            print("PublicKey")
            print(PublicKey)

            res = decrypt(PublicKey)

            assert res['code'] == 80000000
            assert res['data']
        except Exception as e:
            print(e)
            raise



