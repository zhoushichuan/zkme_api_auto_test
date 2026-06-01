"""
Normal MEID流程相关API
使用邮箱登录，商户号: M2023081120589054071383888306057
"""
import json
import os
import time

from requests import post

from common.handle_redis import read_redis
from common.handle_ini import get_conf, set_conf
from common.handle_yaml import get_yaml_config
from common.http_utils import post_nest, post_wg
from common.a35_auto_testing.lib.utils.MsgAesCryptor import MsgAesCryptor
from common.block_chain.generate_wallet_address import generate_wallets
from api.widget.guest_did import download_random_face_image
import requests


# 商户配置 - 从配置文件读取
def get_normal_mch_no():
    return get_conf('normal_meid_info', 'mch_no', 'blockchain_config')

def get_normal_api_key():
    return get_conf('normal_meid_info', 'api_key', 'blockchain_config')


def check_email_normal(email: str):
    """checkEmail接口"""
    data = {'email': email}
    res = post_wg(get_yaml_config('widget', 'checkEmail'), data)
    return res


def send_digits_normal(email: str):
    """发送验证码接口"""
    data = {'email': email}
    res = post_nest(get_yaml_config('nest', 'sendDigits'), data)
    print(f'发送验证码: {res}')
    return res


def verify_digits_normal(email: str, digits: str):
    """验证验证码接口"""
    data = {"email": email, "digits": digits}
    res = post_nest(get_yaml_config('nest', 'verifyDigits'), data)
    print(f'验证验证码: {res}')
    return res


def sign_in_with_custom_token(custom_token: str):
    """调用谷歌的signInWithCustomToken接口"""
    url = 'https://identitytoolkit.googleapis.com/v1/accounts:signInWithCustomToken?key=YOUR_GOOGLE_API_KEY'
    headers = {
        "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36",
        "Content-Type": "application/json;charset=UTF-8"
    }
    data = {
        'returnSecureToken': 'true',
        'token': custom_token
    }
    requests.packages.urllib3.disable_warnings()
    res = post(url, json=data, headers=headers, verify=False)
    r = json.loads(res.text)
    print(f'idToken==>> {r.get("idToken", "")[:50]}...')
    return r


def lookup_token(id_token: str):
    """调用谷歌的lookup接口校验token"""
    url = 'https://identitytoolkit.googleapis.com/v1/accounts:lookup?key=YOUR_GOOGLE_API_KEY'
    headers = {
        "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36",
        "Content-Type": "application/json;charset=UTF-8"
    }
    data = {'idToken': id_token}
    requests.packages.urllib3.disable_warnings()
    res = post(url, json=data, headers=headers, verify=False)
    r = json.loads(res.text)
    return r


def get_access_token_normal(mch_no: str = None, api_key: str = None):
    """
    获取access_token
    入参: {"appId":"M2023081120589054071383888306057","apiKey":"YOUR_API_KEY","apiModePermission":0,"lv":2}
    """
    if mch_no is None:
        mch_no = get_normal_mch_no()
    if api_key is None:
        api_key = 
    data = {
        "appId": mch_no,
        "apiKey": api_key,
        "apiModePermission": 0,
        "lv": 2
    }
    res = post_nest(get_yaml_config('nest', 'get'), data)
    print(f'accessToken: {res}')
    if res.get('code') == 80000000:
        return res['data']['accessToken']
    return None


def popup_login_normal(id_token: str, access_token: str, wallet_address: str, mch_no: str = None):
    """
    popup登录接口
    入参: {"idToken":"xxx","mchNo":"M2023081120589054071383888306057","accessToken":"xxx","isAuthedPolicy":false,"outBizAccount":"钱包地址"}
    """
    if mch_no is None:
        mch_no = get_normal_mch_no()
    data = {
        'idToken': id_token,
        'mchNo': mch_no,
        'accessToken': access_token,
        'isAuthedPolicy': False,
        'outBizAccount': wallet_address
    }
    print(f'popup_login data==> {data}')
    res = post_wg(get_yaml_config('widget', 'login'), data)
    print(f'popup_login===> {res}')
    if res.get('code') == 80000000:
        set_conf('token', 'normal_wg_token', res['data']['token'])
    return res


def get_user_info_normal():
    """获取用户信息"""
    data = {"blockchainId": 7}
    res = post_wg(get_yaml_config('widget', 'getUserInfo'), data)
    print(f'getUserInfo==> {res}')
    return res


def get_mch_config_normal(config_type: int = 1):
    """
    获取商户配置
    POST /popup/api/getMchConfig
    入参: {"type":1}
    """
    data = {"type": config_type}
    res = post_wg(get_yaml_config('widget', 'getMchConfig'), data)
    print(f'getMchConfig==> {res}')
    return res


def get_threshold_key_normal():
    """
    获取门限密钥
    POST /popup/getThresholdKey
    入参: {}
    """
    data = {}
    res = post_wg(get_yaml_config('widget', 'getThresholdKey'), data)
    print(f'getThresholdKey==> {res}')
    return res


def get_qr_code_token_normal():
    """获取QrCodeToken"""
    data = {}
    res = post_wg(get_yaml_config('widget', 'getQrCodeToken'), data)
    print(f'getQrCodeToken==> {res}')
    return res


def get_qr_code_status_normal(qr_code_token: str):
    """获取QrCode状态"""
    data = {"qrCodeToken": qr_code_token}
    res = post_wg(get_yaml_config('widget', 'getQrCodeStatus'), data)
    print(f'getQrCodeStatus==> {res}')
    return res


def get_session_id_normal(client_type: str = "widget", task: str = "meid"):
    """获取SessionId"""
    data = {
        "clientType": client_type,
        "task": task
    }
    res = post_wg(get_yaml_config('widget', 'getSessionId'), data)
    print(f'getSessionId==> {res}')
    return res


def get_session_id_result_normal(session_id: str, client_type: str = "widget", task: str = "meid"):
    """获取SessionId结果"""
    data = {
        "sessionId": session_id,
        "clientType": client_type,
        "task": task
    }
    res = post_wg(get_yaml_config('widget', 'getSessionIdResult'), data)
    print(f'getSessionIdResult==> {res}')
    return res


def post_image_normal(zkme_id: str, img_path: str = None):
    """
    上传人脸图片
    POST /popup/appUserDid/post_image
    入参:
    {
        'zkmeId': MsgAesCryptor.encrypt_text(zkmeid),
        'postData': MsgAesCryptor.encrypt_img(str(img_path)),
        'verifyCode': MsgAesCryptor.encrypt_text(VERIFY_CODE),
        'dataType': MsgAesCryptor.encrypt_text('face'),
        'sceneType': MsgAesCryptor.encrypt_text('search_face_vector')
    }
    """
    # 每次都下载新的随机人脸图片
    downloaded_path = download_random_face_image()
    if downloaded_path is None:
        # 下载失败则使用已有图片
        BASE_DIR = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
        downloaded_path = os.path.join(BASE_DIR, 'ID_image', 'meid_picture.jpg')
    
    if img_path is None:
        img_path = downloaded_path
    
    VERIFY_CODE = 'FaceRecognitionDemo20230101!'
    
    payload = {
        'zkmeId': MsgAesCryptor.encrypt_text(zkme_id),
        'postData': MsgAesCryptor.encrypt_img(str(img_path)),
        'verifyCode': MsgAesCryptor.encrypt_text(VERIFY_CODE),
        'dataType': MsgAesCryptor.encrypt_text('face'),
        'sceneType': MsgAesCryptor.encrypt_text('search_face_vector')
    }
    
    res = post_wg(get_yaml_config('widget', 'post_image'), payload)
    print(f'post_image==> {res}')
    return res


def get_seal_public_key_normal():
    """获取Seal公钥"""
    data = {}
    res = post_wg(get_yaml_config('widget', 'getSealPublicKey'), data)
    print(f'getSealPublicKey==> {res}')
    return res


def create_did_normal(face_vector: str, face_id: str, client_type: str = "widget"):
    """创建DID"""
    data = {
        "faceVector": face_vector,
        "faceId": face_id,
        "clientType": client_type
    }
    res = post_wg(get_yaml_config('widget', 'create_zkmeid_kyc_vector'), data)
    print(f'createDid==> {res}')
    return res


def email_login_flow_normal(email: str, mch_no: str = None, wallet_address: str = None):
    """
    完整的邮箱登录流程
    1. checkEmail
    2. sendDigitsV2
    3. verifyDigits
    4. signInWithCustomToken
    5. lookup
    6. get access_token
    7. popup login
    
    返回: {'id_token': xxx, 'access_token': xxx, 'wg_token': xxx, 'zkme_id': xxx}
    """
    if mch_no is None:
        mch_no = get_normal_mch_no()
    try:
        # 1. 检查邮箱
        check_email_normal(email)
        
        # 2. 发送验证码
        digit = read_redis(2, 'VERIFY_DIGITS_' + email)
        if digit is None:
            r = send_digits_normal(email)
            if r.get('code') == 80000000:
                digit = read_redis(2, 'VERIFY_DIGITS_' + email)
        
        # 3. 验证验证码
        time.sleep(1)
        r = verify_digits_normal(email, digit)
        custom_token = r['data']['customToken']
        
        # 4. 签名customToken获取idToken
        r = sign_in_with_custom_token(custom_token)
        id_token = r['idToken']
        
        # 5. lookup校验token
        lookup_token(id_token)
        
        # 6. 获取access_token
        access_token = get_access_token_normal(mch_no)
        
        # 7. popup登录
        if wallet_address is None:
            wallet_address = generate_wallets(1)[0]['address']
        
        r = popup_login_normal(id_token, access_token, wallet_address, mch_no)
        wg_token = r['data']['token'] if r.get('code') == 80000000 else None
        
        # 存储token
        if wg_token:
            set_conf('token', 'wg_token', wg_token)
        
        # 8. 获取用户信息，得到zkmeId
        user_info = get_user_info_normal()
        zkme_id = user_info.get('data', {}).get('zkmeId')
        
        return {
            'id_token': id_token,
            'access_token': access_token,
            'wg_token': wg_token,
            'zkme_id': zkme_id,
            'wallet_address': wallet_address
        }
    except Exception as e:
        print(f'邮箱登录流程异常: {e}')
        import traceback
        traceback.print_exc()
        return None


if __name__ == '__main__':
    # 测试
    from common.random_email import generate_random_email
    email = generate_random_email()
    result = email_login_flow_normal(email)
    print(result)

