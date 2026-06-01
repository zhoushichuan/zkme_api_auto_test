import allure
import pytest

from api.widget.get_country_credential_list import get_country_credential_list
from api.widget.get_qr_code import get_qr_token, get_qr_status
from api.widget.get_user_info import get_user_info
from api.widget.upload_AML import upload_aml
from common.handle_yaml import get_yaml_config
from common.http_utils import post_wg


class TestGetCountryCredentialList():
    @allure.title('获取国家支持的证件类型')
    @pytest.mark.parametrize('country',['CHN','JPN','USA'])
    def test_get_country_credential_list(self,country):
        #请求接口
        r = get_country_credential_list(country)
        if country=='CHN':
            assert r['code'] == 80000000
            assert r['data']['credentialTypeList']== ["1", "2"]
        else:
            assert r['code'] == 80000000
            assert r['data']['credentialTypeList'] == ["1", "2","4"]



