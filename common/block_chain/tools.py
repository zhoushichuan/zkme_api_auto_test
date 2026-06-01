from requests import post
import json
def pro_evm_delete_account(email):
    '''生产环境删除账号'''
    url = 'https://popupapi.zk.me/manager/deleteUserByEmailList'
    headers = {
        "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/124.0.0.0 Safari/537.36",
        "Content-Type": "application/json;charset=UTF-8"
    }
    data = [email]
    res = post(url, json=data, headers=headers)
    r = json.loads(res.text)
    print('解绑结果:', r)
    return r




def pro_evm_delete_meid(email):
    '''生产环境删除meid'''
    url = 'https://popupapi.zk.me/manager/deleteDidByEmailList'
    headers = {
        "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/124.0.0.0 Safari/537.36",
        "Content-Type": "application/json;charset=UTF-8"
    }
    data = [email]
    res = post(url, json=data,headers=headers)
    r = json.loads(res.text)
    print('解绑结果:',r)
    return r

if __name__=='__main__':
    pro_evm_delete_account("test92@zkme.xyz")