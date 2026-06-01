# coding=utf-8
"""
@Author: Freshield
@Contact: yangyufresh@163.com
@File: t2_api.py
@Time: 2023-03-27 16:04
@Last_update: 2023-03-27 16:04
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
sys.path.append(str(Path(__file__).resolve().parent.parent))

import os
import time
import json
import requests
from lib.MsgAesCryptor import MsgAesCryptor


def post_image():
    BASE_DIR = Path(__file__).parent
    img_path = Path(BASE_DIR) / 'data' / 'test0.jpeg'
    url = f'https://test-face-print.bitkinetic.com/post_image'
    VERIFY_CODE = 'FaceRecognitionDemo20230101!'

    json_data = {
        'zkmeId': MsgAesCryptor.encrypt_text('musk0'),
        'postData': MsgAesCryptor.encrypt_img(str(img_path)),
        'verifyCode': MsgAesCryptor.encrypt_text(VERIFY_CODE),
        'dataType': MsgAesCryptor.encrypt_text('face'),
        'sceneType': MsgAesCryptor.encrypt_text('search_face_vector')
    }

    begin = time.time()
    response = requests.post(url, json=json_data)
    print(f'cost time: {time.time() - begin}s')

    print(response)
    print(response.text)
    print(response.json().keys())
    image_id = response.json()['data']['id']
    image_id = MsgAesCryptor.decrypt_base64(image_id, ret_str=True)
    print(image_id)
    image_data = response.json()['data']['data']
    image_data = MsgAesCryptor.decrypt_base64(image_data, ret_str=True)
    image_data = json.loads(image_data)
    print(image_data)
    print(len(image_data))

if __name__=='__main__':
    post_image()