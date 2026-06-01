"""
Guest钱包登录相关接口
"""
import json
import requests
from requests import post
from eth_account import Account
from eth_account.messages import encode_defunct

from common.handle_ini import set_conf, get_conf
from common.handle_yaml import get_yaml_config
from common.handle_time import get_cur_time_ms
from common.http_utils import post_guest
from common.block_chain.generate_wallet_address import generate_wallets


def get_guest_access_token(app_id: str, api_key: str, api_mode_permission: int = 1):
    """
    获取guest登录所需的accessToken
    调用 /api/token/get 接口
    """
    requests.packages.urllib3.disable_warnings()
    url = get_conf('host', 'nest_domain_bak') + '/api/token/get'
    headers = {
        "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/142.0.0.0 Safari/537.36",
        "Content-Type": "application/json"
    }
    payload = {
        "appId": app_id,
        "apiKey": api_key,
        "apiModePermission": api_mode_permission
    }
    res = post(url, json=payload, headers=headers, verify=False)
    r = json.loads(res.text)
    print(f'/api/token/get==response==>', r)
    if r.get('code') == 80000000:
        return r['data']['accessToken']
    return None


def sign_message_with_wallet(private_key: str, wallet_address: str):
    """
    使用钱包私钥签名消息
    """
    timestamp = get_cur_time_ms()
    message = f"Greetings from zkMe!\n\nSign this message to allow the use of the following wallet address for logging into zkMe account:\n\n{wallet_address}\n\nThis signature will not cost you any fees.\n\nTimestamp: {timestamp}"
    
    # 签名消息
    message_encoded = encode_defunct(text=message)
    signed_message = Account.sign_message(message_encoded, private_key=private_key)
    signature = signed_message.signature.hex()
    
    return {
        'message': message,
        'signature': '0x' + signature if not signature.startswith('0x') else signature,
        'timestamp': timestamp
    }


def guest_wallet_login(wallet_address: str, private_key: str, mch_no: str, chain_id: str = "7001"):
    """
    钱包签名登录guest接口
    1. 获取accessToken
    2. 签名消息
    3. 调用登录接口
    """
    # 1. 获取accessToken
    api_key =  'api_key', 'blockchain_config')
    access_token = get_guest_access_token(mch_no, api_key)
    if not access_token:
        print("获取accessToken失败")
        return None
    
    # 2. 签名消息
    sign_result = sign_message_with_wallet(private_key, wallet_address)
    
    # 3. 调用登录接口
    payload = {
        "accessToken": access_token,
        "apiIsSign": 1,
        "chainId": chain_id,
        "mchNo": mch_no,
        "message": sign_result['message'],
        "signature": sign_result['signature'],
        "userWalletAddress": wallet_address
    }
    
    res = post_guest(get_yaml_config('widget', 'guestLogin'), payload, token='', mch_no=mch_no)
    
    if res.get('code') == 80000000:
        token = res['data']['token']
        # 存储token
        set_conf('token', 'guest_token', token)
        # 存储钱包地址
        set_conf('guest_info', 'wallet_address', wallet_address, 'blockchain_config')
        print(f'guest_token==>> {token}')
        return token
    else:
        print(f'guest登录失败: {res}')
        return None


def init_guest_wallet_login(mch_no: str = None):
    """
    初始化guest钱包登录流程
    1. 生成钱包
    2. 执行登录
    3. 返回钱包信息
    """
    if mch_no is None:
        mch_no = get_conf('guest_info', 'mch_no', 'blockchain_config')
    
    # 生成钱包
    wallet = generate_wallets(1)[0]
    wallet_address = wallet['address']
    private_key = wallet['private_key']
    
    # 存储钱包信息
    set_conf('guest_info', 'wallet_address', wallet_address, 'blockchain_config')
    set_conf('guest_info', 'private_key', private_key, 'blockchain_config')
    
    # 执行登录
    token = guest_wallet_login(wallet_address, private_key, mch_no)
    
    return {
        'wallet_address': wallet_address,
        'private_key': private_key,
        'token': token
    }


if __name__ == '__main__':
    # 测试
    result = init_guest_wallet_login('M2023090710586561890921590905413')
    print(result)
