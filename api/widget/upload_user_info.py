from common.handle_ini import get_conf, set_conf
from common.handle_yaml import get_yaml_config
from common.http_utils import post_web, post_wg


def upload_user_info(country,gender,token=None):
    '''uploadUserInfo接口封装'''
    #请求数据
    data = {"country":country,"gender":gender}
    #请求接口
    res = post_wg(get_yaml_config('widget','uploadUserInfo'),data,token)
    print('upload_user_info=>>',res)
    return res

if __name__=='__main__':
    upload_user_info('x','F')