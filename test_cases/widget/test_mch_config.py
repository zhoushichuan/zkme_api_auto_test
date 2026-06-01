import allure
import pytest

from api.widget.get_mch_config import get_mch_config


class TestMchConfig():
    @allure.title('获取evm商户配置信息')
    @pytest.mark.parametrize('type',[1])
    def test_get_evm_mch_config(self,type):
        #请求接口
        r = get_mch_config(type)
        assert r['code'] == 80000000