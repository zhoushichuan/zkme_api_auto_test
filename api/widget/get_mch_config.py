from common.handle_yaml import get_yaml_config
from common.http_utils import post_wg


def get_mch_config(type):
    '''getMchConfig接口封装'''
    #请求数据
    data = {'type':type}
    #请求接口
    res = post_wg(get_yaml_config('widget','getMchConfig'),data)
    print(res)
    return res