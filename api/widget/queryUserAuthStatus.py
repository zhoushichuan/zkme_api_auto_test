from common.handle_ini import get_conf, set_conf
from common.handle_yaml import get_yaml_config
from common.http_utils import post_web, post_wg
from api.widget.get_user_info import get_user_info
import allure


def queryUserAuthStatus():

    #请求数据
    res_zkmeId = get_user_info()
    zkmeId = res_zkmeId['data']['zkmeId']
    data = {"typeId": 1, "zkmeId": zkmeId}
    #请求接口
    res = post_wg(get_yaml_config('widget','queryUserAuthStatus'),data)
    allure.attach(
        body="请求参数：\n{}\n返回：\n{}".format(data,res),
        name="接口参数",
        attachment_type=allure.attachment_type.TEXT)

    return res

if __name__=='__main__':
    queryUserAuthStatus()