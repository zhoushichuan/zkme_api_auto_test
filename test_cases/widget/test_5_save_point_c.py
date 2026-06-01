import allure
import pytest

from api.widget.get_mch_config import get_mch_config
from api.widget.zkme_kyc import save_point_c




class TestSavePointC():
    @pytest.mark.skip(reason='重复用例')
    @allure.title('ocr验证')
    def test_save_point_c(self):
        #请求接口
        r = save_point_c()
        assert r['code'] == 80000000 and r['msg']=='success'