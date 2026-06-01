from common.handle_ini import get_conf, set_conf
from common.handle_yaml import get_yaml_config
from common.http_utils import post_web, post_wg




def bindingaddress_binding(blockchainId,walletAddress,zkmeId):
    '''binding接口封装'''
    #请求数据
    data = {"blockchainId":blockchainId,"walletAddress":walletAddress,"zkmeId":zkmeId}
    #请求接口
    res = post_wg(get_yaml_config('widget','binding'),data)
    return res

if __name__=='__main__':
    bindingaddress_binding()