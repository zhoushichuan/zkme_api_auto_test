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
from config import DATA_DIR
from lib.flow.try_liveness import try_liveness
from lib.flow.try_post_image import try_post_image
from lib.flow.try_kyc_flow import try_kyc_flow


def auto_testing(
    zkme_id='musk0', mch_no='zkme', client_type='python', task='kyc', geo='tokyo',
    img_path=DATA_DIR/'test0.jpeg', data_type='face', scene_type='verify_face_id_vector',
    apiDataPermission=0, wallet_address=None):
    # test liveness
    try_liveness(zkme_id, mch_no, client_type, task, geo, wallet_address)

    # test post image
    try_post_image(zkme_id, img_path, data_type, scene_type)

    # test kyc flow
    try_kyc_flow(zkme_id, img_path, data_type, scene_type, client_type, mch_no, apiDataPermission, wallet_address)


if __name__ == "__main__":
    import uuid
    zkme_id = uuid.uuid4().hex
    auto_testing(zkme_id)
    