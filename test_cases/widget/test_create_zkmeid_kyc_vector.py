import allure
import pytest

from api.widget.get_user_info import get_user_info
from api.widget.get_wg_token import get_wg_login_token_by_email
from api.widget.zkme_kyc import create_zkmeid_kyc_vector, post_image
from common.a35_auto_testing.lib.utils.MsgAesCryptor import MsgAesCryptor
from common.handle_ini import set_conf, get_conf
from common.random_email import generate_random_email


class TestCreateZkmeidKycVector():
    @allure.title('创建zkmeid kyc的人脸向量')
    def test_create_zkmeid_kyc_vector(self):
        email = generate_random_email()
        set_conf('email', 'email2', email)
        # email = get_conf('email','email1')
        #登录获取token
        token = get_wg_login_token_by_email(email)
        #获取faceid
        face_image = 'live_picture.jpeg'
        res = post_image(face_image,token)
        image_id = res['data']['id']
        face_id = MsgAesCryptor.decrypt_base64(image_id, ret_str=True)
        r = create_zkmeid_kyc_vector(face_id,token=token)
        # faceTmpId = r['data']['faceTmpId']
        # set_conf('user_info', 'face_tmp_id', faceTmpId)
        print('==create_zkmeid_kyc_vector==',r)
        assert r['data']['data'] == True

