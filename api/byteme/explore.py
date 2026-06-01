from common.handle_yaml import get_yaml_config
from common.http_utils import post_byteme
import json

def received_customer_input(tgId,headimg):
    '''接收用户信息'''
    data = {
        "tgId": tgId,
        "workflowCode": "FT_EN",
        "param": {
            "headImg": headimg
        }
    }
    res = post_byteme(get_yaml_config('byteme','receivedCustomerInput'), data)
    print('receivedCustomerInput:', res)
    return res
if __name__=='__main__':
    received_customer_input('7773162453')