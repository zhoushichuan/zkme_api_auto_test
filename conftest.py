import os

import pytest

from api.dashboard.log_in_dashboard import login_ds
from api.widget.get_user_info import get_user_info
from api.widget.get_wg_token import get_wg_login_token_by_email
from api.widget.guest_login import init_guest_wallet_login
from common.handle_ini import get_conf, set_conf
import json
from api.web.get_web_token import get_web_login_token
from common.random_email import generate_guerrilla_email, release_guerrilla_email
from common import consts

@pytest.fixture(scope='session',autouse=True)
def get_login_token():
    '''获取登录token'''
    print('===用例前置条件===')
    #使用 Guerrilla Mail 生成随机邮箱账号
    email = generate_guerrilla_email()
    set_conf('email','email1',email)
    #登录widget
    get_wg_login_token_by_email(email)
    #获取zkmeid
    get_user_info()
    #登录dashboard获取token-advance
    login_ds()
    # 登录dashboard获取token-std
    login_ds('std')
    #登录web
    get_web_login_token(email)
    #登录guest钱包
    init_guest_wallet_login()

    yield
    
    print('===用例后置条件===')
    release_guerrilla_email(email)




if __name__=='__main__':
    current_dir = os.getcwd()
    result_dir = current_dir + '/test_reports/pytest_result'

    print(result_dir)
