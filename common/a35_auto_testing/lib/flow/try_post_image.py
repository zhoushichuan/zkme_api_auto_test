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

import json
from common.a35_auto_testing.lib.logs import LOGGER
from common.a35_auto_testing.config import VERIFY_CODE, DATA_DIR
from common.a35_auto_testing.lib.api_test.call_post_image import call_post_image
from common.a35_auto_testing.lib.utils.MsgAesCryptor import MsgAesCryptor



def try_post_image(zkme_id='musk0', img_path=DATA_DIR/'test0.jpeg', data_type='face', scene_type='verify_face_id_vector'):
    LOGGER.info(f'Begin to try post image')
    # post image
    LOGGER.info(f'begin to post image, zkme_id={zkme_id}, img_path={img_path}, data_type={data_type}, scene_type={scene_type}')
    post_image_res = call_post_image(zkme_id=zkme_id, img_path=img_path, data_type=data_type, scene_type=scene_type)
    
    post_image_res = post_image_res.json()
    image_data = post_image_res['data']['data']
    image_id = post_image_res['data']['id']
    # Short the result display
    post_image_res['data']['data'] = ''
    LOGGER.info(f'post image result: {post_image_res}')
    
    image_data = MsgAesCryptor.decrypt_base64(image_data, ret_str=True)
    image_data = json.loads(image_data)
    LOGGER.info(f'image_data: {image_data.keys()}')
    image_id = MsgAesCryptor.decrypt_base64(image_id, ret_str=True)
    LOGGER.info(f'image_id: {image_id}')
    LOGGER.info(f'End to try post image\n{"="*100}')


if __name__ == '__main__':
    try_post_image()
