from common.handle_ini import get_conf, set_conf
from common.handle_yaml import get_yaml_config
from common.http_utils import post_web, post_wg
import allure


def upload_txld(blockchainId,kycStatus):
    '''upload_txld接口封装'''
    #请求数据
    data = {"blockchainId":blockchainId,"kycStatus":kycStatus}
    #请求接口
    res = post_wg(get_yaml_config('widget','upload_txld'),data)

    return res

