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

from common.a35_auto_testing.config import VERIFY_CODE,DATA_DIR
from common.a35_auto_testing.lib.logs import LOGGER
sys.path.append(str(Path(__file__).resolve().parent.parent.parent))
import json
from common.a35_auto_testing.lib.api_test.call_post_image import call_post_image
from common.a35_auto_testing.lib.utils.MsgAesCryptor import MsgAesCryptor
from common.a35_auto_testing.lib.api_test.call_create_zkmeid_kyc_vector import call_create_zkmeid_kyc_vector
from common.a35_auto_testing.lib.api_test.call_finalize_kyc_vector import call_finalize_kyc_vector


def try_kyc_flow(
    zkme_id='musk0', img_path=DATA_DIR/'test0.jpeg', data_type='face', scene_type='verify_face_id_vector',
    client_type='python', mch_no='zkme', apiDataPermission=0, wallet_address=None):
    LOGGER.info(f'Begin to try kyc flow')

    # post image
    LOGGER.info(f'begin to post image, zkme_id={zkme_id}, img_path={img_path}, data_type={data_type}, scene_type={scene_type}')
    post_image_res = call_post_image(zkme_id=zkme_id, img_path=img_path, data_type=data_type, scene_type=scene_type)
    post_image_res = post_image_res.json()
    image_id = post_image_res['data']['id']
    image_id = MsgAesCryptor.decrypt_base64(image_id, ret_str=True)
    LOGGER.info(f'image_id: {image_id}')

    # create kyc vector
    face_vector = ''
    LOGGER.info(
        f'begin to create kyc vector, zkme_id={zkme_id}, image_id={image_id}, face_vector={face_vector}, '
        f'client_type={client_type}, mch_no={mch_no}, apiDataPermission={apiDataPermission}, wallet_address={wallet_address}')
    face_tmp_id = f'{zkme_id}_tmp'
    kyc_vector_res = call_create_zkmeid_kyc_vector(
        zkme_id, image_id, face_tmp_id, face_vector, client_type, mch_no, apiDataPermission, wallet_address)
    LOGGER.info(f'create kyc vector response: {kyc_vector_res.json()}')

    # finalize kyc vector
    LOGGER.info(f'begin to finalize kyc vector, zkme_id={zkme_id}, face_tmp_id={face_tmp_id}, mch_no={mch_no}, wallet_address={wallet_address}')
    finalize_kyc_res = call_finalize_kyc_vector(zkme_id, face_tmp_id, mch_no, wallet_address)
    LOGGER.info(f'finalize kyc vector response: {finalize_kyc_res.json()}')
    
    
    LOGGER.info(f'End to try post image\n{"="*100}')


if __name__ == '__main__':
    try_kyc_flow()
