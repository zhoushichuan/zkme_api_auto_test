from common.handle_ini import get_conf, set_conf
from common.handle_yaml import get_yaml_config
from common.http_utils import post_web, post_wg
import allure


def verifier(payload):
    '''verifier接口封装'''
    #请求数据
    data = {"category":1,"payload":payload}
    #请求接口
    res = post_wg(get_yaml_config('widget','verifier'),data)
    allure.attach(
        body="请求参数：\n{}\n返回：\n{}".format(data,res),
        name="接口参数",
        attachment_type=allure.attachment_type.TEXT)
    return res

if __name__=='__main__':
    verifier("1234")