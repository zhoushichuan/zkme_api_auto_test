import allure
import pytest

from api.widget.get_qr_code import get_qr_token, get_qr_status, get_token_by_qr_code_token
from common.handle_yaml import get_yaml_config
from common.http_utils import post_wg


class TestQrCode():
    @allure.title('获取qr code token')
    def test_get_qr_code_token(self):
        #请求接口
        r = get_qr_token()
        assert r['code'] == 80000000
        assert r['data']['qrCodeToken']
    @allure.title('获取未过期的qr码状态')
    def test_get_qr_code_status(self):
        # 请求接口获取qr token
        qr_token = get_qr_token()
        token = qr_token['data']['qrCodeToken']
        # 请求接口
        r = get_qr_status(token)
        assert r['code'] == 80000000
        assert r['data']['status']=='0'


    # @allure.title('获取已使用过的qr码状态')
    # @pytest.mark.parametrize('token',['MTZmNDhkNzYwZmE0NDhiNTkxMDZkODQzMzBiNTE2YzUtMTcyMDQ5MjA3MTUyNA=='])
    # def test_get_qr_code_status_used(self,token):
    #     # 请求接口
    #     r = get_qr_status(token)
    #     assert r['code'] == 80000000
    #     assert r['data']['status']=='1'
    #
    @allure.title('获取已过期的qr码状态')
    @pytest.mark.parametrize('token', ['NTcyNGZhY2U3M2RiNDk4NDhiZDAzMDJlYjFlZDI3MGItMTcyMDQ5MDMzNzcyNQ=='])
    def test_get_qr_code_status_expire(self, token):
        # 请求接口
        r = get_qr_status(token)
        assert r['code'] == 80000000
        assert r['data']['status'] == '2'
    @allure.title('qc码未过期，h5扫码登录成功')
    def test_get_token_by_qr_code_token(self):
        # 请求接口获取qr token
        qr_token = get_qr_token()
        token = qr_token['data']['qrCodeToken']
        # 请求接口
        r = get_token_by_qr_code_token(token)
        assert r['code'] == 80000000
        assert r['data']['token'] and r['data']['firebaseToken']
    @pytest.mark.parametrize('token',['ZTk4NDA1NTI0YTBkNGYyOThiZDc5YmI4NTk3MmViNGMtMTcyMDQ5Mjg5MzM1NQ=='])
    @allure.title('qc码已过期，h5扫码登录失败')
    def test_get_token_by_qr_code_expire_token(self,token):
        # # 请求接口获取qr token
        # qr_token = get_qr_token()
        # token = qr_token['data']['qrCodeToken']
        # 请求接口
        r = get_token_by_qr_code_token(token)
        assert r['code'] == 80000000
        assert r['data']['token'] == None