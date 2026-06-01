import json

from api.widget.get_threshold_key import get_threshold_key
from common.block_chain.P_256_encrypt import encrypt_private_key
from common.handle_ini import get_conf, set_conf
from common.handle_yaml import get_yaml_config
from common.http_utils import post_web, post_wg


def upload_threshold_key(thresholdKey=None):
    '''uploadThresholdKey接口封装'''
    #请求数据
    if thresholdKey==None:
        private_key = encrypt_private_key()
        thresholdKey_dict = {"c1":{"x":private_key.get('x'),
                                   "y":private_key.get('y')
                                   },
                              "c2":private_key.get('c2'),
                              "c3":private_key.get('c3'),
                              "c4":private_key.get('c4')
                             }

        data = {"thresholdKey": thresholdKey_dict}
    else:
        data = {"thresholdKey": thresholdKey}
    #请求接口
    res = post_wg(get_yaml_config('widget','uploadThresholdKey'),data)
    print('uploadThresholdKey=>>',res)
    return res

if __name__=='__main__':
    upload_threshold_key()