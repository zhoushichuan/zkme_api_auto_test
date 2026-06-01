from common.handle_yaml import get_yaml_config
from common.http_utils import post_wg, post_phone


def save_point_c():
    '''获取公钥文件'''
    #请求数据
    #请求接口
    res = post_phone(get_yaml_config('widget','savePointC'))
    print(res)
    return res


if __name__=='__main__':
    save_point_c()