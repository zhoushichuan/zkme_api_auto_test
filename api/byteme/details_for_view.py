from common.handle_yaml import get_yaml_config
from common.http_utils import post_byteme
import json
import time
def details_for_view(tgId,reportOrderId):
    '''接收用户信息'''
    data = {
        "tgId": tgId,
        "reportOrderId": reportOrderId
    }
    res = post_byteme(get_yaml_config('byteme','detailsForView'), data)
    print('detailsForView:', res)
    return res

def polling_report_status(tgId, reportOrderId):
    '''轮询报告状态'''
    # 轮询report_details_for_view接口
    while True:
        time.sleep(10)
        r = details_for_view(tgId, reportOrderId)
        if r['code'] == 80000000 and r['data'].get('reportStatus') == 'COMPLETE':
            return 'COMPLETE'
        else:
            pass

if __name__=='__main__':
    details_for_view('7773162453','c1u7v00083qst00n6183zu')