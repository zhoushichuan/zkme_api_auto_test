import base64
import json
from os import urandom

# from Crypto.Cipher import AES
from cryptography.hazmat.backends import default_backend
from cryptography.hazmat.primitives.ciphers import Cipher,algorithms,modes

from common.a35_auto_testing.lib.utils.MsgAesCryptor import MsgAesCryptor
from common.aes_encrypt_decrypt_dashboard import aes_encrypt
from common.handle_ini import get_conf, set_conf
from cryptography.hazmat.primitives import padding
# from Crypto.Util.Padding import pad, unpad

from common.handle_yaml import get_yaml_config
from common.http_utils import post_nest, post_ds


#
# key = ''
# # key_b64 = base64.b64encode(key.encode('utf-8'))
# key_byte = key.encode('utf-8')
# print('key_byte',key_byte)
# iv1 = urandom(16)
# print('iv1',iv1)

def aes_ecb_encrypt(plain_text: bytes,key: bytes,iv:bytes, ret_base64_str=True):
    """AES CBC加密"""
    # 创建一个Cipher实例，指定算法、模式和密钥，以及初始化向量
    cipher = Cipher(algorithms.AES(key), modes.CBC(iv), backend=default_backend())
    encryptor = cipher.encryptor()
    #PKCS7填充
    padder = padding.PKCS7(128).padder()
    padded_data = padder.update(plain_text) + padder.finalize()
    # 加密数据
    ct = encryptor.update(padded_data) + encryptor.finalize()

    # 转为Base64
    encrypted_text = base64.b64encode(ct)
    print('encrypted_text',encrypted_text)
    if ret_base64_str:
        encrypted_text = encrypted_text.decode('utf-8')
        print('encrypted_text==>',encrypted_text)
    return {'ct':ct,'encrypted_text':encrypted_text}

def aes_ecb_decrypt(ciphertext, key,ret_base64_str=True):
    # 创建一个Cipher实例，指定算法、模式和密钥
    cipher = Cipher(algorithms.AES(key), modes.ECB(), backend=default_backend())
    decryptor = cipher.decryptor()
    # 解密数据
    padded_plaintext = decryptor.update(ciphertext) + decryptor.finalize()
    # 去除填充
    unpadder = padding.PKCS7(algorithms.AES.block_size).unpadder()
    plaintext = unpadder.update(padded_plaintext) + unpadder.finalize()
    print('plaintext==>',plaintext)
    if ret_base64_str:
        encrypted_text = plaintext.decode('utf-8')
        print('decrypted_text==>',encrypted_text)
    return plaintext
def login_ds(kyc_versions='adv'):
    '''登录dashboard'''
    if kyc_versions in ['adv','advance']:
        email = get_conf('mch_info', 'email', 'blockchain_config')
        email_pw = get_conf('mch_info', 'email_pw', 'blockchain_config')
    elif kyc_versions in ['std','standard']:
        email = get_conf('mch_info', 'email_std', 'blockchain_config')
        email_pw = get_conf('mch_info', 'email_std_pw', 'blockchain_config')
    else:
        email = get_conf('mch_info', 'email_spl', 'blockchain_config')
        email_pw = get_conf('mch_info', 'email_spl_pw', 'blockchain_config')
    #原始数据
    data = {
            "ia": email,
            "ip": email_pw,
            "vc": 'rivs',
            "vt": '78303059-c21a-47be-8531-a7529c0c8695'
    }
    #ia,ip,vc,vt转成base64
    ia_b64 = base64.b64encode(data['ia'].encode('utf-8'))
    ia_str = ia_b64.decode('utf-8')
    ip_64 = base64.b64encode(data['ip'].encode('utf-8'))
    ip_str = ip_64.decode('utf-8')
    vc_b64 = base64.b64encode(data['vc'].encode('utf-8'))
    vc_str = vc_b64.decode('utf-8')
    vt_b64 = base64.b64encode(data['vt'].encode('utf-8'))
    vt_str = vt_b64.decode('utf-8')
    #更新data
    data['ia'] = ia_str
    data['ip'] = ip_str
    data['vc'] = vc_str
    data['vt'] = vt_str
    print('data==>',data)
    #原始数据转成字符串
    json_str = json.dumps(data)
    #将json字符串转成byte
    # byte_data = json_str.encode('utf-8')
    #对data进行AES EBC加密
    payload = aes_encrypt(json_str)
    # encrypted_text = payload.get('encrypted_text')
    # aes_ecb_decrypt(payload.get('ct'),key_byte)
    # print('payload==>',encrypted_text)
    dt = {'payload':payload}
    # #请求数据
    res = post_nest(get_yaml_config('nest','validate'),dt,kyc_versions)
    if kyc_versions in ['adv','advance']:
        set_conf('dashboard_user_info', 'itoken', res['data'].get('iToken'), 'blockchain_config')
    elif kyc_versions in ['std','standard']:
        set_conf('dashboard_user_info','itoken_std',res['data'].get('iToken'),'blockchain_config')
    elif kyc_versions in ['spl','simple']:
        set_conf('dashboard_user_info', 'itoken_spl', res['data'].get('iToken'), 'blockchain_config')
    return res['data'].get('iToken')
# def login_dashboard():
#     #请求数据
#     data = {'payload':get_conf('dashboard_user_info','payload','blockchain_config')}
#     #请求接口
#     res = post_nest(get_yaml_config('nest','validate'),data)
#     #把token写入配置文件
#     set_conf('dashboard_user_info','iToken',res['data'].get('iToken'),'blockchain_config')
def logout_dashboard(kyc_versions='adv'):
    '''退出登录dashboard'''
    r = post_ds(get_yaml_config('dashboard','logout'),kyc_versions)
    return r
if __name__=='__main__':
    # login_dashboard()
    # login_ds()
    login_ds('autotest_stephanie31@example.org','Auto_test123456')
    # logout_dashboard()