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
from common.a35_auto_testing.config import VERIFY_CODE, Get_session_id_result_url


def call_get_session_id_result(
    session_id, zkme_id='musk0', mch_no='zkme', client_type='python', task='kyc', geo='tokyo', wallet_address=None):
    # get session id result
    post_data = {
        'verifyCode': VERIFY_CODE,
        'sessionId': session_id,
        'zkmeId': zkme_id,
        'mchNo': mch_no,
        'clientType': client_type,
        'task': task,
        'geo': geo,
        'walletAddress': wallet_address
    }
    response = requests.post(Get_session_id_result_url, json=post_data,verify=False)
    return response


if __name__ == '__main__':
    from common.a35_auto_testing.lib.api_test.call_get_session_id import call_get_session_id
    response = call_get_session_id()
    session_id = response.json()['data']['data']['SessionId']
    response = call_get_session_id_result(session_id)
    print(json.dumps(response.json(), indent=4))
