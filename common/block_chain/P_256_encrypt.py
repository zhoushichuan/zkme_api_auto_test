import base64
import json
import hashlib
from common.handle_json import read_json, write_json

from Crypto.Cipher import AES
from Crypto.Util import Counter
from Crypto.Util.Padding import pad
from cryptography.hazmat.primitives.ciphers import Cipher, algorithms, modes
import os
from Crypto.PublicKey import ECC
import random
import secrets  # 添加密码学安全的随机数生成器
from Crypto.Util.number import long_to_bytes,bytes_to_long
import binascii
from Crypto.Hash import keccak # 以太坊中的哈希算法：keccak256
from Crypto.Util.Padding import pad

from api.widget.get_public_key import get_public_key
from api.widget.get_threshold_key import get_threshold_key
from common.handle_ini import set_conf, get_conf
from Crypto.Random import get_random_bytes
import base64

from common.handle_picture import image_to_byte
from common.handle_yaml import get_yaml_config, set_yaml_data
from common.http_utils import post_phone, post_phone_file

ec = 'P-256'
BYTES_SIZE = len(long_to_bytes(ECC._curves[ec].p))
print('BYTES_SIZE',BYTES_SIZE)

def encrypt_private_key():
    '''加密'''
    # 生成P-256椭圆曲线基点
    # P为基点
    p = int(ECC._curves[ec].order)
    P = ECC.EccPoint(x=ECC._curves[ec].Gx, y=ECC._curves[ec].Gy, curve=ec)
    # 共享钥
    sk_1: int = random_in_range(0, p)
    # 门限私钥
    sk_2: int = random_in_range(0, p)
    # ssi私钥
    sk_3: int = random_in_range(0, p)
    # 共享公钥c1
    pk_S: ECC.EccPoint = sk_1 * P
    set_conf('user_info', 'share_key', sk_1)
    #ssi公钥
    ssi_pub_key: ECC.EccPoint = sk_3 * P
    #rpk_user
    rpk_user: ECC.EccPoint = ssi_pub_key * sk_1
    #c2
    c2_ru = sk_2 ^ bytes_to_long(hash_from_point(rpk_user))
    print('c2_ru===>',c2_ru)
    #c3_byte
    c3_byte = hash_from_point_and_32bytes(rpk_user,long_to_bytes(sk_2))
    #c3_byte
    c4_byte = hash_from_point_and_32bytes_2(pk_S,long_to_bytes(sk_2),c3_byte)
    #公钥转字节
    bts = point_to_bytes(pk_S)
    #c2转字节
    # c2_byte = point_to_bytes(c2_ru)
    c2_byte = long_to_bytes(c2_ru,BYTES_SIZE)
    #c3_hash转字节
    #公钥字节转hex
    c1 = binascii.hexlify(bts).decode('utf-8')
    set_conf('user_info', 'public_key', c1)
    x = c1[:64]
    y = c1[64:]
    #c2字节转hex
    c2 = binascii.hexlify(c2_byte).decode('utf-8')
    print('c2==',c2)
    # C3字节转hex
    c3 = binascii.hexlify(c3_byte).decode('utf-8')
    # C4字节转hex
    c4 = binascii.hexlify(c4_byte).decode('utf-8')
    print('c1===>',c1,len(c1))
    print('X:',x,'Y:',y)
    print('c2===>',c2,len(c2))
    print('c3====>',c3,len(c3))
    print('c4====>',c4,len(c4))
    #保存ssi私钥
    set_conf('user_info', 'ssi_private_key', sk_3)
    print('ssi_private_key==>',sk_3)
    return {'sk_3':sk_3,'c1':c1,'x':'0x'+x,'y':'0x'+y,'c2':'0x'+c2,'c3':'0x'+c3,'c4':'0x'+c4}


'''解密'''

def decrypt_private_key():
    '''通过私钥解密出公钥'''
    decrypt_key = get_threshold_key()
    decrypt_data = json.loads(decrypt_key['data'])
    # write_json(decrypt_data,'data1')
    print('decrypt_key==>',decrypt_key,type(decrypt_key))
    ssi_private_key = get_conf('user_info','ssi_private_key')
    c1_x = decrypt_data['c1'].get('x')
    c1_x64 = int(c1_x[2:],16)
    c1_y = decrypt_data['c1'].get('y')
    c1_y64 = int(c1_y[2:],16)
    c2 = decrypt_data.get('c2')
    print('c2==>',c2)
    c2_64 = c2[2:]
    c3 = decrypt_data.get('c3')
    c3_64 = c3[2:]
    # c1_point = ECC.EccPoint(x=c1_x64, y=c1_y64, curve=ec)
    c1_point = ECC.EccPoint(x=c1_x64, y=c1_y64, curve=ec)
    c2_byte =  bytes.fromhex(c2_64)
    c3_byte =  bytes.fromhex(c3_64)
    print('c3_byte',c3_byte)
    c1_point = c1_point * int(ssi_private_key)
    c1_hash = hash_from_point(c1_point)
    plain_text = bytes_to_long(c2_byte) ^ bytes_to_long(c1_hash)
    c3_ = hash_from_point_and_32bytes(c1_point,long_to_bytes(plain_text))
    print('c3_',c3_)
    if c3_byte != c3_:
        raise ValueError('值不相等')
    print('c3_',c3_)
    #门限秘钥
    print('plain_text==>','0x'+str(plain_text),len(str(plain_text)))
    set_conf('user_info', 'threshold_private_key', '0x'+str(plain_text))
    #门限公钥
    P = ECC.EccPoint(x=ECC._curves[ec].Gx, y=ECC._curves[ec].Gy, curve=ec)
    p_th = int(plain_text) * P
    byte_p = point_to_bytes(p_th)
    publicKey_p = binascii.hexlify(byte_p).decode('utf-8')
    set_conf('user_info', 'threshold_public_key', publicKey_p)
    print('p_th',publicKey_p,type(publicKey_p))
    return {'plain_text_hex':'0x'+ str(plain_text),'plain_text':str(plain_text),'publicKey_p':publicKey_p}

def save_point_c_decrypt_encrypt():
    '''save_point_c加解密'''
    # from api.widget.get_public_key import get_public_key
    client_pub_key = get_conf('user_info', 'threshold_public_key')
    x1 = client_pub_key[:64]
    y1 = client_pub_key[64:]
    c_pub_key = ECC.EccPoint(x=int(x1, 16), y=int(y1, 16), curve='P-256')
    # 请求get_public_key接口
    r = get_public_key(client_pub_key)
    x = r['data']['x']
    y = r['data']['y']
    s_pub_key = ECC.EccPoint(x=int(x, 16), y=int(y, 16), curve='P-256')
    poly_point = c_pub_key + s_pub_key
    print('poly_point==>',poly_point)
    return poly_point

def get_cjs_aes_key_fixed(password: str, salt=None):
    """修复后的密钥派生函数，与前端TypeScript实现保持一致"""
    try:
        # 正确处理十六进制密码 - 与前端hexToBytes保持一致
        if len(password) % 2 == 0 and all(c in '0123456789abcdefABCDEF' for c in password):
            password_bytes = bytes.fromhex(password)
        else:
            password_bytes = password.encode('utf-8')
    except ValueError:
        password_bytes = password.encode('utf-8')
    
    # 转换为base64，与前端实现保持一致
    pwd_base64_bytes = base64.b64encode(password_bytes)
    
    if salt:
        # 如果提供了salt，假设它是base64编码的
        try:
            salt_bytes = base64.b64decode(salt)
        except:
            salt_bytes = salt.encode('utf-8')
    else:
        # 使用密码学安全的随机数生成16字节salt
        salt_bytes = secrets.token_bytes(16)
    
    # 使用与前端相同的PBKDF2参数
    # 前端使用：PBKDF2(pwdAsWord, saltAsWord, {hasher: algo.SHA1, keySize: 8, iterations: 10000})
    # keySize: 8 表示 8 * 32bit = 256bit = 32字节
    key = hashlib.pbkdf2_hmac('sha1', pwd_base64_bytes, salt_bytes, 10000, 32)
    
    print('Fixed key derivation:', {
        'password_hex': password_bytes.hex(),
        'salt_hex': salt_bytes.hex(),
        'key_hex': key.hex()
    })
    
    return {
        'key': key,
        'salt_base64_byte': salt_bytes
    }

# 保持向后兼容，但使用修复后的实现
def get_cjs_aes_key(password: str, salt=None):
    """向后兼容的包装函数"""
    return get_cjs_aes_key_fixed(password, salt)
def encrypt_with_ctr_fixed(password: str, plaintext: str):
    """修复后的CTR加密函数，与前端实现保持一致"""
    # 生成一次IV并复用（修复IV重复生成问题）
    iv = secrets.token_bytes(16)
    
    # 使用修复后的密钥派生函数
    key_dict = get_cjs_aes_key_fixed(password)
    key = key_dict['key']
    
    # 正确的CTR模式实现
    ctr = Counter.new(128, initial_value=int.from_bytes(iv, byteorder='big'))
    cipher = AES.new(key, AES.MODE_CTR, counter=ctr)
    
    # 加密明文
    plaintext_bytes = plaintext.encode('utf-8')
    ciphertext = cipher.encrypt(plaintext_bytes)
    
    # 返回与前端一致的格式
    result = {
        "iv": base64.b64encode(iv).decode('utf-8'),
        "salt": base64.b64encode(key_dict['salt_base64_byte']).decode('utf-8'),
        "ct": base64.b64encode(ciphertext).decode('utf-8')
    }
    
    print('CTR Encryption Result:', {
        'iv_hex': iv.hex(),
        'salt_hex': key_dict['salt_base64_byte'].hex(),
        'key_hex': key.hex(),
        'ciphertext_hex': ciphertext.hex()
    })
    
    return result

# 保持向后兼容
def encrypt_with_Ctr(password= plaintext=None):
    """向后兼容的包装函数"""
    if password is None or plaintext is None:
        raise ValueError("密码和明文不能为空")
    return encrypt_with_ctr_fixed(password, plaintext)

def threshold_encrypt_fixed(poly_point, plain_text):
    """修复后的门限加密函数，使用安全随机数生成器"""
    # 使用密码学安全的随机数生成私钥
    p = int(ECC._curves[ec].order)
    P = ECC.EccPoint(x=ECC._curves[ec].Gx, y=ECC._curves[ec].Gy, curve=ec)
    crypto_key = generate_secure_private_key()  # 使用安全的随机数生成器
    
    print('secure_crypto_key:', crypto_key)
    key_point: ECC.EccPoint = crypto_key * P
    
    # 使用修复后的point转换函数
    key_byte = point_to_bytes_fixed(key_point)
    poly_point_byte = point_to_bytes_fixed(poly_point)
    
    # 字节转成hex
    key_hex = binascii.hexlify(key_byte).decode('utf-8')
    poly_point_hex = binascii.hexlify(poly_point_byte).decode('utf-8')
    
    print('key_hex:', key_hex, 'length:', len(key_hex))
    print('poly_point_hex:', poly_point_hex, 'length:', len(poly_point_hex))
    
    # 使用修复后的CTR加密
    cipher_text = encrypt_with_ctr_fixed(key_hex, plain_text)
    
    # 使用修复后的椭圆曲线加密
    encrypt_keypoint = encrypt_key_point_fixed(key_point, poly_point)
    
    print('encrypt_keypoint:', encrypt_keypoint)
    print('cipher_text:', cipher_text)
    
    return {
        "encrypt_keypoint": encrypt_keypoint,
        'cipher_text': cipher_text,
        'ploy_point_hex': poly_point_hex
    }

# 保持向后兼容
def threshold_encrypt(ploy_point, plain_text):
    """向后兼容的包装函数"""
    return threshold_encrypt_fixed(ploy_point, plain_text)


def encrypt_key_point_fixed(keypoint, polypoint):
    """修复后的椭圆曲线点加密函数，使用安全随机数生成器"""
    p1 = int(ECC._curves[ec].order)
    P1 = ECC.EccPoint(x=ECC._curves[ec].Gx, y=ECC._curves[ec].Gy, curve=ec)
    
    # 使用密码学安全的随机数生成器
    k = generate_secure_private_key()
    print(f'Generated secure k: {k}')
    
    # ElGamal加密：c1 = k*G, c2 = keypoint + k*polypoint
    c1: ECC.EccPoint = k * P1
    p: ECC.EccPoint = polypoint * k
    c2: ECC.EccPoint = keypoint + p
    
    # 使用修复后的point转换函数
    c1_byte = point_to_bytes_fixed(c1)
    c2_byte = point_to_bytes_fixed(c2)
    
    # 字节转成hex
    c1_hex = binascii.hexlify(c1_byte).decode('utf-8')
    c2_hex = binascii.hexlify(c2_byte).decode('utf-8')
    
    print('c1_hex:', c1_hex, 'length:', len(c1_hex))
    print('c2_hex:', c2_hex, 'length:', len(c2_hex))
    
    # 确保每个坐标都是64位十六进制（32字节）
    if len(c1_hex) != 128 or len(c2_hex) != 128:
        raise ValueError(f"点坐标长度不正确: c1={len(c1_hex)}, c2={len(c2_hex)}")
    
    c1_x = c1_hex[:64]
    c1_y = c1_hex[64:]
    c2_x = c2_hex[:64]
    c2_y = c2_hex[64:]
    
    result = {'c1': {'x': c1_x, 'y': c1_y}, 'c2': {'x': c2_x, 'y': c2_y}}
    print('Encrypted keypoint result:', json.dumps(result, indent=2))
    
    return result

# 保持向后兼容
def encrypt_key_point(keypoint, ploypoint):
    """向后兼容的包装函数"""
    return encrypt_key_point_fixed(keypoint, ploypoint)

def identity_document_file():
    '''身份证明文件处理'''
    id_image = base64.b64encode(image_to_byte('ID_card.jpg'))
    id_image_str = id_image.decode('utf-8')
    idBacksideImage = base64.b64encode(image_to_byte('ID_card_reverse_side.jpg'))
    idBacksideImage_str = idBacksideImage.decode('utf-8')
    liveImage = base64.b64encode(image_to_byte('live_picture.jpeg'))
    liveImage_str = liveImage.decode('utf-8')
    ocrData = read_json('ocr_data')
    data = {'idImage':id_image_str,
            'idBacksideImage':idBacksideImage_str,
            'liveImage':liveImage_str,
            'ocrData':ocrData}
    print('identity_data',data)
    return json.dumps(data)
def save_point_c():
    '''获取公钥文件'''
    #请求数据
    id_data = identity_document_file()
    poly_point = save_point_c_decrypt_encrypt()
    pub_key = decrypt_private_key()
    thresh_data = threshold_encrypt(poly_point,id_data)
    data = {'c1':thresh_data['encrypt_keypoint']['c1'],
            'c2':thresh_data['encrypt_keypoint']['c2'],
            'cipherText':json.dumps(thresh_data['cipher_text']),
            'publickey':pub_key.get('publicKey_p'),
            'commonPublicKey':thresh_data['ploy_point_hex'],
            'faceTmpId':get_conf('user_info','face_tmp_id'),
            'credentialType':1,
            'countryCode':'CHN',
            }
    #请求接口
    write_json(data,'savepointc')
    file_path = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
    file_path_final = str(file_path).replace("\\","/")
    print('file_path_final',file_path_final)
    file_obj = {
        'file':('savepointc.json',open(f"{file_path}/data/savepointc.json", "r"),json)
    }
    # j = read_json('save_point_c')
    # with open("D:\\zkme_autotest\\zkme_auto_test_dev\\zkme_auto_test\\data\\savePointC.txt", "r") as file:
    #     content = file.read()
    #     print('content==',type(content))
    res = post_phone_file(get_yaml_config('widget','savePointC'),file_obj)
    print('savePointC==>',res)
    return res




def random_in_range(a: int, b: int) -> int:
    """ Return a cryptographically secure random number r with a <= r <= b. """
    return secrets.randbelow(b - a + 1) + a

def generate_secure_private_key() -> int:
    """生成密码学安全的椭圆曲线私钥"""
    p = int(ECC._curves[ec].order)
    return secrets.randbelow(p - 1) + 1
def point_to_bytes_fixed(point: ECC.EccPoint) -> bytes:
    """修复后的点转换函数，确保与前端格式一致"""
    print('Converting point:', point)
    
    # 确保坐标长度一致（32字节），与前端保持一致
    x_bytes = point.x.to_bytes(32, byteorder='big')
    y_bytes = point.y.to_bytes(32, byteorder='big')
    
    # 拼接x和y坐标，总共64字节
    point_bytes = x_bytes + y_bytes
    
    print(f'Point bytes: x={x_bytes.hex()}, y={y_bytes.hex()}')
    print(f'Total length: {len(point_bytes)} bytes')
    
    return point_bytes

# 保持向后兼容
def point_to_bytes(point: ECC.EccPoint) -> bytes:
    """向后兼容的包装函数"""
    return point_to_bytes_fixed(point)


def hash_from_point(point: ECC.EccPoint):
    """ 相当于H(x坐标:32bytes || y坐标:32bytes || bst:32bytes)  每个部分都是BYTES_SIZE个字节 """
    hash_fct = keccak.new(digest_bits=256)
    hash_fct.update(point_to_bytes(point))
    return hash_fct.digest()

def hash_from_point_and_32bytes(point: ECC.EccPoint, bts :bytes):
    """ 相当于H(x坐标:32bytes || y坐标:32bytes || bst:32bytes)  每个部分都是BYTES_SIZE个字节 """
    hash_fct = keccak.new(digest_bits=256)
    hash_fct.update(point_to_bytes(point))
    hash_fct.update(bts)
    return hash_fct.digest()


def hash_from_point_and_32bytes_2(point: ECC.EccPoint, bts :bytes,bts2:bytes):
    """ 相当于H(x坐标:32bytes || y坐标:32bytes || bst:32bytes)  每个部分都是BYTES_SIZE个字节 """
    hash_fct = keccak.new(digest_bits=256)
    hash_fct.update(point_to_bytes(point))
    hash_fct.update(bts)
    hash_fct.update(bts2)
    return hash_fct.digest()

def keccak256(input_data: bytes) -> bytes:
    """
    计算给定数据的Keccak-256哈希值。

    :param input_data: 输入数据（字节串）
    :return: Keccak-256哈希值（字节串）
    """
    hash_object = keccak.new(digest_bits=256)
    hash_object.update(input_data)
    return hash_object.digest()

if __name__=='__main__':
    #1.登录
    #2.get_user_info 写zkmeid

    #3.调用generate_ssi_wallet

    #4.上传门限秘钥,调用upload_threshold_key

    #5.查询门限秘钥
    # get_threshold_key()
    #6.
    save_point_c()


