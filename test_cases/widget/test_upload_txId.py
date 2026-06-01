

import allure
import pytest


from api.widget.upload_txId import upload_txld

from common.handle_ini import get_conf

from common.handle_mysql import HandleMysql


import os
from api.widget.get_wg_token import get_wg_login_token_by_email
class TestUpload_txld():

        #获取全部的chain_id和blockchain
    chain_mes = []
    blockchain_sql = "SELECT id,blockchain from  `zkme`.`app_blockchain_info`"
    try:
        handle_mysql=HandleMysql("test","zkme")
    except Exception as e:
        print(e)
    handle_mysql.conn_mysql()

    sql_res=handle_mysql.query_sql(blockchain_sql)
    for i in range(len(sql_res)):
        id=sql_res[i]["id"]
        blockchain=sql_res[i]["blockchain"]
        chain_mes.append([id, blockchain])

    @pytest.mark.skip(reason="跳过")
    @allure.title('kyc状态正常,发送验证信息')
    def test_correct_upload_txld(self):
        #请求接口
        try:
            # kycStatus为1说明kyc正常，为2说明kyc异常
            email,blockchainId,blockchain="upload_text1@zkme.xyz",14,"Aptos"
            get_wg_login_token_by_email(email)
            kycStatus=1


            res = upload_txld(blockchainId,kycStatus)
            assert res['code'] == 80000000
        except Exception as e:
            print(e)
            raise

    @pytest.mark.skip(reason="跳过")
    @allure.title('kyc状态异常,发送验证信息')
    def test_error_upload_txld(self):
        #请求接口
        try:
            # kycStatus为1说明kyc正常，为2说明kyc异常
            email, blockchainId, blockchain = "upload_text1@zkme.xyz", 14, "Aptos"
            get_wg_login_token_by_email(email)
            kycStatus = 2
            res = upload_txld(blockchainId,kycStatus)
            assert res['code'] == 80000000
        except Exception as e:
            raise


