

import allure
import pytest

from api.widget.generate_ssi_wallet import generate_ssi_wallet
from api.widget.get_seal_public_key import get_seal_public_key
from api.widget.get_user_info import get_user_info
from common.block_chain.generate_wallet_address import generate_public_key
from common.handle_ini import get_conf


class TestGetSealPublicKey():
    @allure.title('获取公钥文件')
    def test_get_seal_public_key(self):
        try:
            res = get_seal_public_key()
            #断言
            assert res['msg']=='success'
            assert res['code'] == 80000000
            assert len(res['data'])>0
        except Exception as e:
            print(e)





