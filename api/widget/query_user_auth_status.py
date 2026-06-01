from common.handle_ini import get_conf, set_conf
from common.handle_yaml import get_yaml_config
from common.http_utils import post_web, post_wg


def query_user_auth_status():
    '''queryUserAuthStatus接口封装'''
    #请求数据
    data = {
        "typeId":1, #认证类型id
        "zkmeId":get_conf('user_info','zkmeid')
    }
    #请求接口
    res = post_wg(get_yaml_config('widget','queryUserAuthStatus'),data)
    print('res=>>',res)
    return res

if __name__=='__main__':
    query_user_auth_status()