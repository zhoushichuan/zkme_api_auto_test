from common.handle_time import get_cur_time_ms
from common.handle_yaml import get_yaml_config
from common.http_utils import post_byteme
import random

def mining_rewards(tgid):
    '''挖矿'''
    data = {"durationCode":"DEFAULT","tgId":tgid,"zkmeId":""}
    res = post_byteme(get_yaml_config('byteme','duration'), data)
    print('duration:', res)
    return res
def query_user_points(tgid):
    '''查询用户积分'''
    data = {"tgId":tgid,"zkmeId":"","currentTime":get_cur_time_ms()}
    res = post_byteme(get_yaml_config('byteme', 'query'), data)
    print('query:', res)
    return res
def direct(taskcode='INVITE_FRIENDS',invitationCode='XuNyvwQt'):
    '''积分操作'''
    data = {
        "tgId": random.randint(1000000000, 9999999999),
        "invitationCode": invitationCode,
        "taskcode": taskcode,
        "opt": "ADD",
        "delta": "500",
        "zkmeId": ""
    }
    res = post_byteme(get_yaml_config('byteme', 'direct'), data)
    print('direct:', res)
    return res
if __name__=='__main__':
    direct()