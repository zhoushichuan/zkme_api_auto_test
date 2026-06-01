from common.handle_ini import get_conf
from common.handle_yaml import get_yaml_config
from common.http_utils import post_wg


def get_public_key(publicKey):
    '''获取公钥文件'''
    #请求数据
    data = {'publicKey':publicKey}
    #请求接口
    res = post_wg(get_yaml_config('widget','getPublicKey'),data)
    print(res)
    #
    return res


if __name__=='__main__':
    get_public_key(get_conf('user_info','threshold_public_key'))