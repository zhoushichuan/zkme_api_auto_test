import allure
import pytest

from api.dashboard.register_dashboard import register_dashboard
from api.widget.get_wg_token import wg_login, access_token, get_wg_login_token_by_email
from common.handle_ini import get_conf
from common.handle_mysql import HandleMysql


class TestRegisterDashboard():
    @pytest.mark.skip(reason='暂时跳过')
    @allure.title('邮箱注册dashboard')
    def test_register_dashboard(self):
        '''注册dashboard'''
        #注册
        r = register_dashboard()
        #查询mch_no表
        sql = f"select *  from zkme.mch_info where contact_email ='{r['email']}';"
        mch_info = HandleMysql('test', 'zkme').query_sql(sql)
        print('mch_info',mch_info)
        #断言
        assert r['res'].get('code')==80000000 and r['res'].get('msg')=='success'
        assert mch_info


