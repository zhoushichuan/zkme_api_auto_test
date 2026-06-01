import allure
import pytest

from api.widget.ID_scan_process import ID_scan_process
from api.widget.get_mch_config import get_mch_config
from api.widget.get_threshold_key import get_threshold_key
from api.widget.upload_threshold_key import upload_threshold_key
from common.handle_ini import get_conf
from common.handle_mysql import HandleMysql


class TestUploadThresholdKey():
    @allure.title('已存在thresholdKey,再去更新thresholdKey')
    def test_exist_upload_threshold_key(self):
        #通过email查询threshold_key
        email = get_conf('email','email1')
        sql = f"select * from `zkme`.app_user_info aui where email ='{email}' limit 1;"
        threshold = HandleMysql('test','zkme').query_sql(sql)
        print('threshold_key==>',threshold)

        if threshold[0].get('threshold_key') is not None:
            #请求接口
            r = upload_threshold_key(threshold[0]['threshold_key'])
            assert r['code'] == 80201010
            assert r['msg'] == 'thresholdKey has existed!'
        else:
            pass


    @allure.title('不存在thresholdKey,更新thresholdKey')
    def test_upload_threshold_key(self):
        #通过email查询threshold_key
        email = get_conf('email','email1')
        sql = f"select * from zkme.app_user_info aui where email ='{email}' limit 1;"
        threshold = HandleMysql('test', 'zkme').query_sql(sql)
        if threshold == () or threshold[0].get('threshold_key') == None :
            r = upload_threshold_key()
            assert r['code'] == 80000000
            assert r['msg'] == 'success'
        else:
            pass


