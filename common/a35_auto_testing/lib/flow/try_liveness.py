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

from common.a35_auto_testing.lib.logs import LOGGER

sys.path.append(str(Path(__file__).resolve().parent.parent.parent))

from common.a35_auto_testing.lib.api_test.call_get_session_id import call_get_session_id
from common.a35_auto_testing.lib.api_test.call_get_session_id_result import call_get_session_id_result


def try_liveness(
    zkme_id='musk0', mch_no='zkme', client_type='python', task='kyc', geo='tokyo', wallet_address=None):
    LOGGER.info(f'Begin to try liveness')
    # get session id
    LOGGER.info(f'begin to get session id, zkme_id={zkme_id}, mch_no={mch_no}, client_type={client_type}, task={task}, geo={geo}, wallet_address={wallet_address}')
    session_id_res = call_get_session_id(zkme_id, mch_no, client_type, task, geo, wallet_address)
    LOGGER.info(f'get session id response: {session_id_res.json()}')

    # get session id result
    session_id = session_id_res.json()['data']['data']['SessionId']
    LOGGER.info(
        f'begin to get session id result, zkme_id={zkme_id}, mch_no={mch_no}, client_type={client_type}, '
        f'task={task}, geo={geo}, session_id={session_id}, wallet_address={wallet_address}')
    session_id_result_res = call_get_session_id_result(session_id, zkme_id, mch_no, client_type, task, geo, wallet_address)
    LOGGER.info(f'get session id result response: {session_id_result_res.json()}')
    LOGGER.info(f'End to try liveness\n{"="*100}')


if __name__ == '__main__':
    try_liveness()
