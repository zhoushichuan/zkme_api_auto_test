from common.handle_ini import get_conf
from common.handle_yaml import get_yaml_config
from common.http_utils import post_web


def get_user_info(token):
    '''调用getUserInfo接口封装'''
    #请求数据
    data = {}
    #请求接口
    res = post_web(get_yaml_config('web','getUserInfo'),data,token)
    print(res)
    return res


if __name__=='__main__':
    get_user_info(get_conf('token','web_idtoken'))