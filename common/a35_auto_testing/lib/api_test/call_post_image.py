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
sys.path.append(str(Path(__file__).resolve().parent.parent.parent))

import time
import json
import requests
from common.a35_auto_testing.config import VERIFY_CODE, DATA_DIR, Post_image_url
from common.a35_auto_testing.lib.utils.MsgAesCryptor import MsgAesCryptor


def call_post_image(zkme_id='musk0', img_path=DATA_DIR/'test0.jpeg', data_type='face', scene_type='verify_face_id_vector'):
    # post image
    post_data = {
        'zkmeId': MsgAesCryptor.encrypt_text(zkme_id),
        'postData': MsgAesCryptor.encrypt_img(str(img_path)),
        'verifyCode': MsgAesCryptor.encrypt_text(VERIFY_CODE),
        'dataType': MsgAesCryptor.encrypt_text(data_type),
        'sceneType': MsgAesCryptor.encrypt_text(scene_type)
    }
    response = requests.post(Post_image_url, json=post_data,verify=False)
    return response


if __name__ == '__main__':
    response = call_post_image()
    print(json.dumps(response.json(), indent=4))
