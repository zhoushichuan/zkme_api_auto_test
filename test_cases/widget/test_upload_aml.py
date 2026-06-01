import allure
import pytest

from api.widget.get_qr_code import get_qr_token, get_qr_status
from api.widget.get_user_info import get_user_info
from api.widget.upload_AML import upload_aml
from common.handle_yaml import get_yaml_config, get_yaml_data
from common.http_utils import post_wg


class TestUploadAML():
    @allure.title('对用户进行反洗钱校验')
    @pytest.mark.parametrize('encryptText',[get_yaml_data('ID_info','ZHOU_ID_INFO','AML_encryptText')])
    def test_upload_aml(self,encryptText):
        #请求接口
        r = upload_aml(encryptText)
        assert r['code'] == 80000000
        assert r['msg'] == 'success'


