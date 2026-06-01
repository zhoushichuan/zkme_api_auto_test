

import allure
import pytest

from api.widget.generate_ssi_wallet import generate_ssi_wallet
from api.widget.get_user_info import get_user_info
from common.block_chain.generate_wallet_address import generate_public_key
from common.handle_ini import get_conf


class TestGenerateSsiWallet():
    @allure.title('正确的公钥,可正常创建ssi地址')
    def test_correct_public_key_generate_ssi_wallet(self):
        #调用用户信息接口获取zkmeid
        res = get_user_info()
        zkmeId = res['data']['zkmeId']
        #获取公钥
        clientPublicKey = generate_public_key()
        res = generate_ssi_wallet(clientPublicKey,zkmeId)
        #断言
        assert res['data']['walletAddress']
        assert res['code'] == 80000000

    # @allure.title('错误的公钥,可正常创建ssi地址')
    # @pytest.mark.parametrize('clientPublicKey',['test1234567890'])
    # def test_wrong_public_key_generate_ssi_wallet(self,clientPublicKey):
    #     # 调用用户信息接口获取zkmeid
    #     res = get_user_info()
    #     zkmeId = res['data']['zkmeId']
    #     # 获取公钥
    #     clientPublicKey = generate_public_key()
    #     res = generate_ssi_wallet(clientPublicKey, zkmeId)
    #     # 断言
    #     assert res['code'] != 80000000




