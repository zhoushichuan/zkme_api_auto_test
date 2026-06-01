from common.handle_yaml import get_yaml_config
from common.http_utils import post_wg


def get_seal_public_key():
    '''获取公钥文件'''
    #请求数据
    data = {}
    #请求接口
    res = post_wg(get_yaml_config('widget','getSealPublicKey'),data)
    print(res)
    return res


if __name__=='__main__':
    get_seal_public_key()