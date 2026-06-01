from common.handle_ini import get_conf, set_conf
from common.handle_yaml import get_yaml_config
from common.http_utils import post_web, post_wg
import allure


def check_country():
    '''检查国家'''
    #请求数据
    data = {}
    #请求接口
    res = post_wg(get_yaml_config('widget','checkCountry'),data)
    return res

if __name__=='__main__':
    check_country()