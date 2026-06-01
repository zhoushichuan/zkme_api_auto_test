import json
import os

from api.widget.generate_ssi_wallet import generate_ssi_wallet
from api.widget.get_user_info import get_user_info
from api.widget.get_wg_token import get_wg_login_token_by_email
from api.widget.upload_threshold_key import upload_threshold_key
from common.a35_auto_testing.lib.utils.MsgAesCryptor import MsgAesCryptor
from common.aes_encrypt import encrypt
from common.block_chain.P_256_encrypt import identity_document_file, save_point_c_decrypt_encrypt, decrypt_private_key, \
    threshold_encrypt, threshold_encrypt_fixed
from common.block_chain.generate_wallet_address import generate_public_key
from common.handle_ini import get_conf, set_conf, set_face_conf
from common.http_utils import post_web, post_wg, post_phone, post_phone_file,post_app
from common.handle_yaml import get_yaml_config
import base64

from requests import post

from common.get_value_by_key import get_json_value_by_key, parse_field
from common.handle_json import write_json
from common.handle_picture import image_to_byte
from common.random_email import generate_random_email
from common.handle_ini import get_conf, set_conf
from common.handle_yaml import get_yaml_config
from common.http_utils import  post_wg
import allure

def ID_scan_process(image_name):
    '''证件扫描'''
    url = 'https://docreader.zk.me/api/process'
    b64 = base64.b64encode(image_to_byte(image_name))
    #请求参数
    data = {
        "processParam": {
            "scenario": "FullProcess",
            "dateFormat": "yyyy-mm-dd",
            "doublePageSpread": True,
            "imageQa": {
                "moireCheck": True,
                "colornessCheck": True
            }
        },
        "List": [
            {
                "ImageData": {
                "image":'data:image/png;base64,'+b64.decode("utf-8")

                },
                "light": 6,
                "page_idx": 0
            }
        ],
        "systemInfo": {
            "license": "AAEAAKouMk86YPoS6q68ltk9VqfSYkkKJJa3GzNaKFcghmwgzAt4xFrtMY2H7aYlPIfikjqcrbVp98FRPTJ5oqmCRx2a5zKIDDUxps0gmXkaS00EFV13BWqp89axCm2MRuPLBxZxKiTToXka+4LudXB7+h9M0IgF1rFsLxlcnTxZngN65rSHlhXWXWeWuDHbmhEgiWKGV/+y/cXbo1rntGCnjkJoteOwBE1ythIzCkKeIbQvUdKOS5mv5gjGu/EvNZh3a1vtx/22m1GnIHQ9qVi29/pS8N/LmfQXaGsELDRQSUnCCW+Ahh7Yktozwk10kZqXbYsl63k2ewvGVeKNoHTVVLHkAAAAAAAAEC9A5KPLMADsuwcaldKB4tD93NU+GIUkWjMQVuVq/54QepukQiiqxHlKyzZferlrFQeqz3FEa3yihYVcv54+R54XcE8PEz6aqb8rtigkTDG2apu6EntvASnCTPZ73TN9P+n68M9RgmPPZlAeuMGuTXH8gXqynsjVBTSTrzk8d2+rTNF10FDXSKD+SM4Tnwx0CgYcPkMd3aNLIycRpYIfjTzEkDidT1K05WrN2ElwpGWb124Xf8EQSCt9xeL2vfWZjR0yM82xh3rM+ZG/1lQrenZ5H4/m35ZTPpcoFvdQU+//"
        }
    }
    #请求接口
    res = post_app(url,data)
    write_json(res,'ocr_data')
    id_info = parse_field(res,'FieldType','Field_Visual')

    print('============================start==============================')
    print(id_info)
    print('==============================end===============================')
    return {'res':res,'id_info':id_info}


def post_image(ID_Card,token=''):
    '''生成人脸向量'''
    zkmeid = get_conf('user_info','zkmeid')
    BASE_DIR = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
    print('base_dir======>',BASE_DIR)
    img_path = BASE_DIR + '/ID_image/' + f'{ID_Card}'
    # url = f'https://test-face-print.bitkinetic.com/post_image'
    # url = f'https://testzk-zkserpopupapi.bitkinetic.com/appUserDid/post_image'
    VERIFY_CODE = 'FaceRecognitionDemo20230101!'
    # zkmeid = get_conf('user_info','zkmeid')
    json_data = {
        'zkmeId': MsgAesCryptor.encrypt_text(zkmeid),
        'postData': MsgAesCryptor.encrypt_img(str(img_path)),
        'verifyCode': MsgAesCryptor.encrypt_text(VERIFY_CODE),
        'dataType': MsgAesCryptor.encrypt_text('face'),
        'sceneType': MsgAesCryptor.encrypt_text('search_face_vector')
    }
    #请求接口
    res =post_phone(get_yaml_config('widget','post_image'),json_data,token)
    # print('===post_image=>>',res)
    #face_id解密
    image_id = MsgAesCryptor.decrypt_base64(res['data']['id'], ret_str=True)
    #face_data解密
    image_data = MsgAesCryptor.decrypt_base64(res['data']['data'], ret_str=True)
    #face_id和face_data写入配置文件
    set_face_conf('face_info','face_id',image_id)
    set_face_conf('face_info', 'face_data',image_data)
    return res




def create_zkmeid_kyc_vector(faceId,faceVector='',clientType='widget',token=''):
    '''创建KYC向量'''
    #请求数据
    data = {"clientType":clientType,
            "faceId":faceId,
            "faceVector":faceVector,
    }
    #请求接口
    res = post_phone(get_yaml_config('widget','create_zkmeid_kyc_vector'),data,token)
    print("create_zkmeid_kyc_vector==>",res)
    faceTmpId = res['data']['faceTmpId']
    set_conf('user_info', 'face_tmp_id', faceTmpId)
    return res



def save_point_c_fixed():
    '''修复后的加密保存用户OCR证件信息函数'''
    try:
        # 使用修复后的函数
        id_data = identity_document_file()
        poly_point = save_point_c_decrypt_encrypt()
        pub_key = decrypt_private_key()
        thresh_data = threshold_encrypt_fixed(poly_point, id_data)  # 使用修复后的函数
        
        # 修复参数名，与前端保持一致
        data = {
            'c1': thresh_data['encrypt_keypoint']['c1'],
            'c2': thresh_data['encrypt_keypoint']['c2'],
            'cipherText': json.dumps(thresh_data['cipher_text']),
            'publicKey': pub_key.get('publicKey_p'),  # 修正：publickey -> publicKey
            'commonPublicKey': thresh_data['ploy_point_hex'],
            'faceTmpId': get_conf('user_info', 'face_tmp_id'),
            'credentialType': 1,
            'countryCode': 'CHN',
            # 添加缺失的hash字段（如果需要的话）
            # 'cidUniqueHash': calculate_cid_unique_hash_if_needed(),
            # 'nameBirthHash': calculate_name_birth_hash_if_needed()
        }
        
        print('Fixed savePointC data structure:', json.dumps(data, indent=2))
        
        # 请求接口
        write_json(data, 'savepointc')
        file_path = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
        file_path_final = str(file_path).replace("\\", "/")
        print('file_path_final', file_path_final)
        
        file_obj = {
            'file': ('savepointc.json', open(f"{file_path}/data/savepointc.json", "r"), json)
        }
        
        res = post_phone_file(get_yaml_config('widget', 'savePointC'), file_obj)
        print('Fixed savePointC response:', res)
        
        # 验证响应
        if isinstance(res, dict) and res.get('code') == 80000000:
            print('✅ savePointC 调用成功')
        else:
            print('❌ savePointC 调用失败:', res)
            
        return res
        
    except Exception as e:
        print(f'❌ savePointC 执行出错: {str(e)}')
        import traceback
        traceback.print_exc()
        raise

# 保持向后兼容
def save_point_c():
    '''向后兼容的包装函数'''
    return save_point_c_fixed()
def auto_complete_kyc_flow(id_card = 'ID_card.jpg',live_picture = 'live_picture.jpeg'):
    '''完成kyc'''
    #0登录widget
    email = generate_random_email()
    set_conf('email', 'email1', email)
    log_token = get_wg_login_token_by_email(get_conf('email','email1'))
    #1.获取zkmeid,并写入配置文件
    res = get_user_info()
    zkmeId = res['data']['zkmeId']
    #2.获取公钥
    clientPublicKey = generate_public_key()
    #3.生成ssi钱包地址
    generate_ssi_wallet(clientPublicKey, zkmeId)
    #4.证件扫描
    ID_scan_process(id_card)
    #5.人脸扫描
    res = post_image(live_picture)
    image_id = res['data']['id']
    face_id = MsgAesCryptor.decrypt_base64(image_id, ret_str=True)
    #6.创建kyc人脸向量
    create_zkmeid_kyc_vector(face_id,token=log_token)
    #7.上传门限秘钥
    upload_threshold_key()
    #8.加密保存用户OCR证件信息,完成kyc
    r = save_point_c_fixed()
    # #9.调用verifier接口
    # verifier()
    return r


# def verifier(payload,category=1):
#     '''verifier接口封装'''
#     # 将proofs数据转换为base64格式的payload
#     payload = base64.b64encode(json.dumps(proofs_data).encode('utf-8')).decode('utf-8')
    
#     # 请求数据
#     data = {
#         "category": category,  # 1=KYC, 3=GEO
#         "payload": payload
#     }
    
#     # 请求接口
#     res = post_wg(get_yaml_config('widget', 'verifier'), data)
#     allure.attach(
#         body="请求参数：\n{}\n返回：\n{}".format(data, res),
#         name="接口参数",
#         attachment_type=allure.attachment_type.TEXT)
#     return res




if __name__=='__main__':
    # 1.登录
    # 2.get_user_info 写zkmeid

    # 3.调用generate_ssi_wallet

    # 4.上传门限秘钥,调用upload_threshold_key

    # 5.kyc
    # save_point_c()
    auto_complete_kyc_flow()