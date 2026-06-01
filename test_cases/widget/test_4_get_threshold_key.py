import allure
import pytest

from api.widget.ID_scan_process import ID_scan_process
from api.widget.get_mch_config import get_mch_config
from api.widget.get_threshold_key import get_threshold_key


class TestGetThresholdKey():
    @allure.title('获取门限密钥')
    def test_get_threshold_key(self):
        try:
            #请求接口
            r = get_threshold_key()
            assert r['code'] == 80000000
            assert r['msg'] == 'success'
            assert len(r['data'])>0
        except Exception as e:
            print(e)

    # @allure.title('错误的身份证扫描')
    # @pytest.mark.parametrize('photo_name',['ID_card_reverse_side.jpg'])
    # def test_process(self,photo_name):
    #     try:
    #         #请求接口
    #         r = ID_scan_process(photo_name)
    #         assert r['code'] == 80000000
    #     except Exception as e:
    #         print(e)