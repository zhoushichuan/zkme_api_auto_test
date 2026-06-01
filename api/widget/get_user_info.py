from common.handle_ini import get_conf, set_conf
from common.handle_yaml import get_yaml_config
from common.http_utils import post_web, post_wg


def get_user_info(blockchainId=7):
    '''获取用户信息接口封装'''
    #请求数据
    data = {"blockchainId":blockchainId}
    #请求接口
    res = post_wg(get_yaml_config('widget','getUserInfo'),data)
    if res['code'] == 80000000:
    # 把zkmeid地址写入ini文件
        set_conf('user_info', 'zkmeid', res['data']['zkmeId'])
    else:
        pass
    print(res)
    return res

if __name__=='__main__':
    get_user_info()