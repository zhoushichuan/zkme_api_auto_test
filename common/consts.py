# -*- coding:utf-8 -*-
import time
import requests
import os
from common.handle_ini import get_conf
from common.block_chain.generate_wallet_address import generate_public_key
from common.block_chain.P_256_encrypt import encrypt_private_key
from common.handle_ini import get_conf


"""
@project: Api_Automation
@file: Consts.py
@ide: PyCharm
@time: 2021/1/25
接口全局变量
"""
from datetime import datetime
# 接口全局配置
API_ENVIRONMENT_DEBUG = 'debug'
API_ENVIRONMENT_RELEASE = 'release'

# 接口响应时间list，单位毫秒
STRESS_LIST = [2]
private_key = encrypt_private_key()
thresholdKey_dict = {"c1": {"x": private_key.get('x'),
                            "y": private_key.get('y')
                            },
                     "c2": private_key.get('c2'),
                     "c3": private_key.get('c3'),
                     "c4": private_key.get('c4')
                     }



# 接口执行结果list
RESULT_LIST = []
CASE_LIST = []

#失败用例list
FAILCASE_LIST = []

#接口参数依赖的全局变量
email=get_conf('email','email1')

API_EXTRACTPARAM = {"generate_public_key":generate_public_key(),"thresholdKey":thresholdKey_dict,"email":email}
chat_history=[]
#全局session
APIREQUEST = requests.Session()

#预登录token
Logintoken = {
        "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/124.0.0.0 Safari/537.36",
        "Content-Type": "application/json;charset=UTF-8",
        "X-Test": str(True)
    }

# Base dir
BASE_WORKDIR = os.path.abspath(os.path.join(os.path.dirname(__file__), os.pardir))
CONFIG_PATH = os.path.join(BASE_WORKDIR, "Config", "Config.ini")


class AppRuntime:
    DEV = 'dev'
    TEST = 'test'
    BETA = 'prod'
    PROD = 'beta'
