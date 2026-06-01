from common.handle_ini import get_conf, set_conf
from common.handle_yaml import get_yaml_config
from common.http_utils import post_web, post_wg
import allure


def bindingaddress_reportmintstatus(blockchainName,tokenId,txId):

    #请求数据
    #tokenId通过v1/view接口返回
    #txId为资产钱包交易订单号，记录用，不做验证
    data = {"blockchainName":blockchainName,"tokenId":tokenId,"txId":txId}
    #请求接口
    res = post_wg(get_yaml_config('widget','decrypt'),data)


    return res

if __name__=='__main__':
    bindingaddress_reportmintstatus.py()