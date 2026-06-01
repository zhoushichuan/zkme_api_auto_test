from common.handle_ini import get_conf, set_conf
from common.handle_yaml import get_yaml_config
from common.http_utils import post_web, post_wg
import allure


def userIdentitytype_for_requirements():
    '''调用getUserInfo接口封装'''
    #请求数据
    data = {}
    #请求接口
    res = post_wg(get_yaml_config('widget','checkUserIdentityTypeForRequirements'),data)
    allure.attach(
        body="请求参数：\n{}\n返回：\n{}".format(data,res),
        name="接口参数",
        attachment_type=allure.attachment_type.TEXT)
    return res

