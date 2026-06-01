import allure
import pytest

from common.handle_ini import get_conf
from common.handle_yaml import get_yaml_config
from common.http_utils import post_nest


class TestWidgetDesign():
    '''获取用户信息接口'''
    @allure.title('根据商户号，设计widget样式')
    @pytest.mark.parametrize('appId',[get_conf('blockchain','advance_mch_no')])
    def test_widget_style(self,appId):
        #请求数据
        data = {"appId":appId} #项目方号
        #请求接口
        res = post_nest(get_yaml_config('nest','design'),data)
        #断言
        assert res['code'] == 80000000




