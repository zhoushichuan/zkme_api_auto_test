
import allure
import pytest

from api.dashboard.auto_generate_available_mch import auto_generate_available_mch
from api.dashboard.register_dashboard import register_dashboard
from api.widget.get_wg_token import wg_login, access_token, get_wg_login_token_by_email
from common.handle_ini import get_conf
from common.handle_mysql import HandleMysql


class TestAutoGenerateAvailableMch():
    @pytest.mark.skip(reason='暂时跳过')
    @allure.title('自动生成已配置好kyc版本为adv的商户')
    def test_generate_available_mch_kyc_adv(self):
        '''注册dashboard'''
        r = auto_generate_available_mch()
        #断言
        assert r==True

    @pytest.mark.skip(reason='暂时跳过')
    @allure.title('自动生成已配置好kyc版本为std的商户')
    def test_generate_available_mch_kyc_std(self):
        '''注册dashboard'''
        r = auto_generate_available_mch('std')
        # 断言
        assert r == True

