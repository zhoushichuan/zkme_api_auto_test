import os
import requests

from common.handle_ini import get_conf
from common.handle_yaml import get_yaml_config
from common.http_utils import post_guest


def download_random_face_image():
    """
    从 thispersondoesnotexist.com 下载随机人脸图片
    保存到 ID_image/meid_picture.jpg
    """
    url = 'https://thispersondoesnotexist.com/'
    headers = {
        'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/142.0.0.0 Safari/537.36'
    }
    
    BASE_DIR = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
    img_path = BASE_DIR + '/ID_image/meid_picture.jpg'
    
    # 确保目录存在
    os.makedirs(os.path.dirname(img_path), exist_ok=True)
    
    # 下载图片
    requests.packages.urllib3.disable_warnings()
    response = requests.get(url, headers=headers, verify=False)
    if response.status_code == 200:
        with open(img_path, 'wb') as f:
            f.write(response.content)
        print(f'随机人脸图片已保存到: {img_path}')
        return img_path
    else:
        print(f'下载图片失败: {response.status_code}')
        return None


def guest_post_image(wallet_address: str = None, img_path: str = None, mch_no: str = None):
    """
    Guest上传人脸图片
    :param wallet_address: 钱包地址，用于替代zkmeId
    :param img_path: 已不再需要传入，自会生成随机人脸图；保留参数为兼容
    :param mch_no: 商户号
    """
    from common.a35_auto_testing.lib.utils.MsgAesCryptor import MsgAesCryptor
    
    # 统一每次先生成随机图片，失败则回落到已存在的 meid_picture.jpg
    BASE_DIR = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
    fallback_img = os.path.join(BASE_DIR, 'ID_image', 'meid_picture.jpg')

    if mch_no is None:
        mch_no = get_conf('guest_info', 'mch_no', 'blockchain_config')
    if wallet_address is None:
        wallet_address = get_conf('guest_info', 'wallet_address', 'blockchain_config')
    # 始终尝试下载新的人脸图片
    img_path = download_random_face_image()
    if img_path is None:
        # 下载失败则使用之前的 meid_picture.jpg 作为兜底
        img_path = fallback_img
    
    VERIFY_CODE = 'FaceRecognitionDemo20230101!'
    
    payload = {
        'zkmeId': MsgAesCryptor.encrypt_text(wallet_address),  # 使用钱包地址替代zkmeId
        'postData': MsgAesCryptor.encrypt_img(str(img_path)),
        'verifyCode': MsgAesCryptor.encrypt_text(VERIFY_CODE),
        'dataType': MsgAesCryptor.encrypt_text('face'),
        'sceneType': MsgAesCryptor.encrypt_text('search_face_vector'),
        'clientType': MsgAesCryptor.encrypt_text('widget')
    }
    
    res = post_guest(get_yaml_config('widget', 'guestPostImage'), payload, mch_no=mch_no)
    return res


def guest_get_seal_public_key(mch_no: str = None):
    """
    Guest获取Seal公钥
    :param mch_no: 商户号
    """
    if mch_no is None:
        mch_no = get_conf('guest_info', 'mch_no', 'blockchain_config')
    res = post_guest(get_yaml_config('widget', 'guestGetSealPublicKey'), None, mch_no=mch_no)
    return res


def guest_create_did(face_vector: str, face_id: str, wallet_address: str = None, client_type: str = "widget", mch_no: str = None):
    """
    Guest创建DID
    :param face_vector: 人脸向量（从 /guestUserDid/post_image 接口获取）
    :param face_id: 人脸ID（从 /guestUserDid/post_image 接口获取）
    :param wallet_address: 钱包地址
    :param client_type: 客户端类型，默认widget
    :param mch_no: 商户号
    """
    if mch_no is None:
        mch_no = get_conf('guest_info', 'mch_no', 'blockchain_config')
    if wallet_address is None:
        wallet_address = get_conf('guest_info', 'wallet_address', 'blockchain_config')
    
    payload = {
        "faceVector": face_vector,
        "faceId": face_id,
        "clientType": client_type,
        "walletAddress": wallet_address
    }
    res = post_guest(get_yaml_config('widget', 'guestCreateDid'), payload, mch_no=mch_no)
    return res

