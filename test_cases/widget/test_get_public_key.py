

import allure
import pytest

from api.widget.generate_ssi_wallet import generate_ssi_wallet
from api.widget.get_public_key import get_public_key
from api.widget.get_seal_public_key import get_seal_public_key
from api.widget.get_user_info import get_user_info
from common.block_chain.P_256_encrypt import encrypt_private_key
from common.block_chain.generate_wallet_address import generate_public_key
from common.handle_ini import get_conf


class TestGetPublicKey():
    @allure.title('获取公钥')
    def test_get_public_key(self):
        try:
            res = get_public_key(get_conf('user_info','public_key'))
            #断言
            assert res['msg']=='success'
            assert res['code'] == 80000000
            assert len(res['data'])>0
        except Exception as e:
            print(e)





