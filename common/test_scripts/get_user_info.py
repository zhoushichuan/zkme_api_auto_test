import json

import requests


def get_user_info():
    '''接收用户信息'''
    url = 'https://test-agw.zk.me/popup/api/getUserInfo'
    hearder = {"content-type":"application/json;charset=UTF-8",
               "user-agent":"Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/131.0.0.0 Safari/537.36",
               "x-test": "True",
               "authorization":"Yzk2MWM4NmY2MjkxNDBjN2EyYjAwM2FmYTc4YmJlOWYtMTczNDQyODgwNzA5MA==",
               "mchno":"M2024101669695518404906858616865",
               "programno":"202412160045"
               }
    data = {
        "blockchainId":2
    }
    res = requests.post(url,json=data,headers=hearder)
    # h = dict(res.headers)
    r = json.loads(res.text)
    # print('h',h)
    print('r',r)
    return r


if __name__=='__main__':
    get_user_info()