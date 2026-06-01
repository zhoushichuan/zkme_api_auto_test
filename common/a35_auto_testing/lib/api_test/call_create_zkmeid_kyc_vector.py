# coding=utf-8
"""
@Author: Freshield
@Contact: yangyufresh@163.com
@File: a1_bisearch.py
@Time: 2023-10-25 20:58
@Last_update: 2023-10-25 20:58
@Desc: None
@==============================================@
@      _____             _   _     _   _       @
@     |   __|___ ___ ___| |_|_|___| |_| |      @
@     |   __|  _| -_|_ -|   | | -_| | . |      @
@     |__|  |_| |___|___|_|_|_|___|_|___|      @
@                                    Freshield @
@==============================================@
"""
import sys
from pathlib import Path

from common.a35_auto_testing.config import VERIFY_CODE,Create_zkmeid_kyc_vector_url

sys.path.append(str(Path(__file__).resolve().parent.parent.parent))

import json
import requests


def call_create_zkmeid_kyc_vector(
    zkme_id, face_id, face_tmp_id, face_vector='', client_type='python', mch_no='zkme', 
    apiDataPermission=0, wallet_address=None):
    # post image
    post_data = {
        'zkmeId': zkme_id,
        'verifyCode': VERIFY_CODE,
        'faceVector': face_vector,
        'faceId': face_id,
        'clientType': client_type,
        'faceTmpId': face_tmp_id,
        'mchNo': mch_no,
        'apiDataPermission': apiDataPermission,
        'walletAddress': wallet_address,
    }
    response = requests.post(Create_zkmeid_kyc_vector_url, json=post_data,verify=False)
    return response


if __name__ == '__main__':
    from common.a35_auto_testing.lib.utils.MsgAesCryptor import MsgAesCryptor
    from common.a35_auto_testing.lib.api_test.call_post_image import call_post_image
    zkme_id = 'musk240621'
    post_image_res = call_post_image(zkme_id)
    post_image_res = post_image_res.json()
    image_id = post_image_res['data']['id']
    image_id = MsgAesCryptor.decrypt_base64(image_id, ret_str=True)
    print(f'image_id: {image_id}')
    face_tmp_id = f'{zkme_id}_tmp'
    kyc_vector_res = call_create_zkmeid_kyc_vector(zkme_id, image_id, face_tmp_id)
    print(json.dumps(kyc_vector_res.json(), indent=4))
    