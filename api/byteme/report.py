

from common.handle_yaml import get_yaml_config
from common.http_utils import post_byteme
import json
import time
def show_user_report(tgId):
    '''接收用户信息'''
    data = {
            "tgId": tgId
    }
    res = post_byteme(get_yaml_config('byteme','showUserReport'), data)
    print('showUserReport:', res)
    return res

def show_report(tgId,requireResultCode='FT_EN_C2_Q1'):
    '''接收用户信息'''
    data = {
        "tgId": tgId,
        "workflowCode": [
            "FT_EN"
        ],
        "requireResultCode": [
            requireResultCode
        ]
    }
    res = post_byteme(get_yaml_config('byteme','detailsForView'), data)
    print('detailsForView:', res)
    return res
def report_details(tgId,reportOrderId):
    '''接收用户信息'''
    data = {
        "tgId": tgId,
        "reportOrderId": reportOrderId,
        "tag": "report-detail"
    }
    res = post_byteme(get_yaml_config('byteme','details'), data)
    print('details:', res)
    return res
def unlock_report(reportOrderId):
    '''接收用户信息'''
    data = {
        "reportOrderId": reportOrderId,
    }
    res = post_byteme(get_yaml_config('byteme','unlock'), data)
    print('unlock:', res)
    return res
if __name__=='__main__':
    unlock_report('c1u7w001lhaod0305293Jo')