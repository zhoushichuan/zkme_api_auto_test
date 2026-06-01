import allure
import pytest

from api.widget.get_user_info import get_user_info
from api.widget.get_wg_token import access_token, wg_login
from common.handle_ini import get_conf


class TestGetUserInfo():
    '''获取用户信息接口'''

    # @pytest.fixture(scope='class')
    # def class_setup(self):
    #     '''前置条件'''
    #     res = get_user_info()
    #
    #
    @allure.title('evm链，可获取zkmeid')
    @pytest.mark.parametrize('blockchain', [7])
    def test_get_user_info_evm(self,blockchain):
        #调用登录接口获取token
        # acc_token = access_token()
        # token = wg_login(get_conf('token','web_id_token'),acc_token)
        #请求接口
        res = get_user_info(blockchain)
        assert res['code'] == 80000000
        # assert res['data']['walletAddress']
        assert res['data']['zkmeId']

    @allure.title('COSMOS链，正常获取zkmeid')
    @pytest.mark.parametrize('blockchain', [15])
    def test_get_user_info_cosmos(self,blockchain):
        #请求接口
        res = get_user_info(blockchain)
        assert res['code'] == 80000000
        # assert res['data']['walletAddress']
        assert res['data']['zkmeId']
    @allure.title('apto链，正常获取zkmeid')
    @pytest.mark.parametrize('blockchain', [14])
    def test_get_user_info_aptos(self,blockchain):
        #请求接口
        res = get_user_info(blockchain)
        assert res['code'] == 80000000
        # assert res['data']['walletAddress']
        assert res['data']['zkmeId']





