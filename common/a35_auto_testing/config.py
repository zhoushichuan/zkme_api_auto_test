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
import os
import logging
from pathlib import Path

BASE_DIR = Path(__file__).resolve().parent
DATA_DIR = BASE_DIR / 'data'
AES_KEY_PATH = DATA_DIR / 'aes_key'
AES_IV_PATH = DATA_DIR / 'aes_iv'
VERIFY_CODE = "FaceRecognitionDemo20230101!"

############### Urls ###############
Get_session_id_url = 'https://testzk-face-liveness.bitkinetic.com/get_session_id'
Get_session_id_result_url = 'https://testzk-face-liveness.bitkinetic.com/get_session_id_result'
Post_image_url = 'https://test-face-print.bitkinetic.com/post_image'
Create_zkmeid_kyc_vector_url = 'https://test-did-cs.bitkinetic.com/create_zkmeid_kyc_vector'
Finalize_kyc_vector_url = 'https://test-did-cs.bitkinetic.com/finalize_kyc_vector'

############### Number of log files ###############
LOGS_FILE_NAME = 'auto_testing'
LOGS_DIR_PATH = '/www/logs'
LOGS_FILE_LEVEL = logging.INFO
LOGS_STREAM_LEVEL = logging.INFO
SHOW_STREAM_LOGS = True
LOGS_NUM = 1

os.makedirs(LOGS_DIR_PATH, exist_ok=True)
