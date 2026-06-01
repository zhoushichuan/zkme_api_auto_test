from common.handle_ini import get_conf, set_conf
from common.handle_yaml import get_yaml_config
from common.http_utils import post_web, post_wg


def get_threshold_key():
    '''get_threshold_key接口封装'''
    #请求数据
    # data = {}
    #请求接口
    res = post_wg(get_yaml_config('widget','getThresholdKey'))
    print('getThresholdKey==>',res)
    return res

if __name__=='__main__':
    get_threshold_key()