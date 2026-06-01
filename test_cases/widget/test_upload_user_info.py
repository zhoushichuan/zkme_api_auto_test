import allure
import pytest

from api.widget.get_qr_code import get_qr_token, get_qr_status
from api.widget.get_user_info import get_user_info
from api.widget.get_wg_token import get_wg_login_token_by_email
from api.widget.upload_user_info import upload_user_info
from common.handle_ini import get_conf
from common.handle_yaml import get_yaml_config
from common.http_utils import post_wg


class TestUploadUserInfo():
    @allure.title('正确的性别，上传用户信息')
    @pytest.mark.parametrize('country,gender',[('France','F')])
    def test_upload_user_info(self,country,gender):
        #登录widget
        email = get_conf('email','email1')
        token = get_wg_login_token_by_email(email)
        #请求接口
        r = upload_user_info(country,gender,token)
        assert r['code'] == 80000000
        assert r['msg'] == 'success'

    @allure.title('错误的性别,上传用户信息失败')
    @pytest.mark.parametrize('country,gender', [('France', 'a')])
    def test_upload_user_info_fault_gender(self, country, gender):
        # 登录widget
        email = get_conf('email', 'email1')
        token = get_wg_login_token_by_email(email)
        # 请求接口
        r = upload_user_info(country, gender,token)
        assert r['code'] == 80000000
        assert r['msg'] == 'success'




