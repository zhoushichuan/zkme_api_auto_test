import json
import random

import allure
import requests
from requests import get,post,put

from common.handle_ini import get_conf
from common.handle_json import write_json
from common.handle_time import get_cur_time_ms
import pickle

from common.req2test import calcSignature


def __is_json(self, param):
    try:
        json_object = json.loads(param)
    except ValueError as e:
        return False
    return True


def __new_param(self, param):
    try:
        if isinstance(param, str) and self.__is_json(param):
            new_param = json.loads(param)
        elif param == None:
            new_param = ''
        else:
            new_param = param
    except Exception as error:
        new_param = ''
    return new_param

#时间戳
# timestamp = get_cur_time_ms()

def post_web(url,parameters,token=None):
    '''请求web接口'''
    timestamp = get_cur_time_ms()
    try:
        parameters = __new_param(parameters)
    except:
        parameters=parameters
    requests.packages.urllib3.disable_warnings()

    headers = {
        "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/124.0.0.0 Safari/537.36",
        "Content-Type": "application/json;charset=UTF-8",

        "x-appversion":"zkserapi_1.0.0",
        "x-timestamp":str(timestamp),
        "X-Signature":calcSignature(json.dumps(parameters).encode('utf8'), timestamp)
    }
    if token:
        headers['Authorization'] = token
    else:
        if 'login' not in url:
            headers['Authorization'] = get_conf('token','web_token')
        else:
            pass
    with allure.step(url):
        allure.attach(
            body="url\n{}\n\nheaders\n{}\n\nparameters\n{}\n".format(url, str(headers),str(parameters)),
            name="请求参数",
            attachment_type=allure.attachment_type.TEXT
        )
        res = post(get_conf('host','web_domain')+url, json=parameters,headers=headers,verify=False)
        r = json.loads(res.text)
        header = dict(res.headers)
        allure.attach(
            body="response-headers\n:{}\n\nresponse-body\n:{}".format(header, r),
            name="返回参数",
            attachment_type=allure.attachment_type.TEXT
        )
    return r
def post_nest(url,parameters,version='adv'):
    '''请求nest接口'''
    from api.dashboard.log_in_dashboard import login_ds
    requests.packages.urllib3.disable_warnings()
    timestamp = get_cur_time_ms()
    headers = {
        "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/124.0.0.0 Safari/537.36",
        "Content-Type": "application/json;charset=UTF-8",
        # "Mchno": get_conf('mch_info','mch_no','blockchain_config'),
        "x-appversion":"zkserapi_1.0.0",
        "x-timestamp":str(timestamp),
        "X-Signature":calcSignature(json.dumps(parameters).encode('utf8'), timestamp)
    }
    #签名
    # headers["X-Signature"]= calcSignature(json.dumps(parameters).encode('utf8'), timestamp)
    urls = ['/nest/api/account/sendVerifyEmail','/nest/api/account/register','/nest/api/account/verifyLink','/nest/api/auth/validate']
    if version in ['advance','adv']:
        headers['Mchno'] = get_conf('mch_info', 'mch_no', 'blockchain_config')
        if url not in urls:
            headers['Itoken'] = get_conf('dashboard_user_info', 'itoken', 'blockchain_config')
        else:
            pass
    elif version in ['standard','std']:
        headers['Mchno'] = get_conf('mch_info', 'mch_no_std', 'blockchain_config')
        if url not in urls:
            headers['Itoken'] = get_conf('dashboard_user_info', 'itoken_std', 'blockchain_config')
        else:
            pass
    elif version in ['simple','spl']:
        headers['Mchno'] = get_conf('mch_info', 'mch_no_spl', 'blockchain_config')
        if url not in urls:
            headers['Itoken'] = get_conf('dashboard_user_info', 'itoken_spl', 'blockchain_config')
        else:
            pass
    else:
        pass
    with allure.step(url):
        allure.attach(
            body="url\n{}\n\nheaders\n{}\n\nparameters\n{}\n".format(url, str(headers), str(parameters)),
            name="请求参数",
            attachment_type=allure.attachment_type.TEXT
        )
        if url =='/api/token/get':
            res = post(get_conf('host', 'nest_domain_bak') + url, json=parameters, headers=headers, verify=False)
        else:
            res = post(get_conf('host', 'nest_domain') + url, json=parameters, headers=headers, verify=False)
        header = dict(res.headers)
        if res.status_code==401 and version in ['advance','adv']:
            token = login_ds()
            headers['Itoken'] = token
            res = post(get_conf('host', 'nest_domain') + url, json=parameters, headers=headers, verify=False)
            r = json.loads(res.text)
            header = dict(res.headers)
        elif res.status_code==401 and version in ['standard','std']:
            email = get_conf('mch_info', 'email_std', 'blockchain_config')
            email_pw = get_conf('mch_info', 'email_std_pw', 'blockchain_config')
            token = login_ds(email, email_pw,version)
            # token = login_ds()
            headers['Itoken'] = token
            res = post(get_conf('host', 'nest_domain') + url, json=parameters, headers=headers, verify=False)
            r = json.loads(res.text)
            header = dict(res.headers)
        else:
            r = json.loads(res.text)
        allure.attach(
            body="response-body\n:{}\nresponse-header\n:{}".format(r, header),
            name="返回参数",
            attachment_type=allure.attachment_type.TEXT
        )
        print(f'{url}==response==>',r)
    return r
def post_zkme_app(url,parameters,token=''):
    '''请求zkme app 接口'''
    requests.packages.urllib3.disable_warnings()
    timestamp = get_cur_time_ms()
    # session = requests.session()
    headers = {
        "User-Agent": "Dart/3.5 (dart:io)",
        "Content-Type": "application/json;charset=UTF-8",
        "x-appversion":"zkserapi_1.0.0",
        "x-timestamp":str(timestamp),
        "X-Signature":calcSignature(json.dumps(parameters).encode('utf8'), timestamp)
    }
    if token:
        headers['Authorization'] = token
    else:
        if 'login' not in url:
            headers['Authorization'] = get_conf('token','wg_token')
        else:
            pass
    with allure.step(url):
        allure.attach(
            body="url\n{}\n\nheaders\n{}\n\nparameters\n{}\n".format(url, str(headers),str(parameters)),
            name="请求参数",
            attachment_type=allure.attachment_type.TEXT
        )
        res = post(get_conf('host', 'app_domain') + url, json=parameters, headers=headers,verify=False)
        r = json.loads(res.text)
        header = dict(res.headers)
        print('header===>',header)
        allure.attach(
            body="response-headers\n:{}\n\nresponse-body\n:{}".format(header,r),
            name="返回参数",
            attachment_type=allure.attachment_type.TEXT
        )
        print(f'{url}==response==>',r)
    return r

def post_wg(url,parameters=None,token=None,mch_no=None,program_no=None):
    '''请求widget接口'''
    requests.packages.urllib3.disable_warnings()
    timestamp = get_cur_time_ms()
    # session = requests.session()
    headers = {
        "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/124.0.0.0 Safari/537.36",
        "Content-Type": "application/json;charset=UTF-8",
        "x-appversion": "zkserapi_1.0.0",
        "x-timestamp": str(timestamp),
        "X-Signature": calcSignature(json.dumps(parameters).encode('utf8'), timestamp)
    }
    if mch_no==None and program_no==None:
        headers['Mchno'] = get_conf('mch_info', 'mch_no', 'blockchain_config')  #暂时写死
        headers['Programno'] = get_conf('mch_info', 'program_no', 'blockchain_config')   #暂时写死
    else:
        headers['Mchno'] = mch_no
        headers['Programno'] = program_no
    if token:
        headers['Authorization'] = token
    else:
        if 'login' not in url:
            headers['Authorization'] = get_conf('token','wg_token')
        else:
            pass
    with allure.step(url):
        allure.attach(
            body="url\n{}\n\nheaders\n{}\n\nparameters\n{}\n".format(url, str(headers),str(parameters)),
            name="请求参数",
            attachment_type=allure.attachment_type.TEXT
        )
        res = post(get_conf('host', 'widgt_domain') + url, json=parameters, headers=headers,verify=False)
        r = json.loads(res.text)
        header = dict(res.headers)
        print('header===>',header)
        allure.attach(
            body="response-headers\n:{}\n\nresponse-body\n:{}".format(header,r),
            name="返回参数",
            attachment_type=allure.attachment_type.TEXT
        )
        print(f'{url}==response==>',r)
    return r
def post_wg_file(url,files=None):
    '''请求widget接口'''
    timestamp = get_cur_time_ms()
    requests.packages.urllib3.disable_warnings()
    # session = requests.session()
    headers = {
        "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/124.0.0.0 Safari/537.36",
        "Content-Type": "application/json;charset=UTF-8",
        "Mchno": get_conf('blockchain','advance_mch_no'),  # 暂时写死
        "Programno": get_conf('blockchain','advance_program_No'),  # 暂时写死
        "X-Test":str(True)
    }
    if 'login' not in url:
        headers['Authorization'] = get_conf('token','wg_token')
    else:
        pass
    with allure.step(url):
        allure.attach(
            body="url\n{}\n\nheaders\n{}\n\nparameters\n{}\n".format(url, str(headers),str(files)),
            name="请求参数",
            attachment_type=allure.attachment_type.TEXT
        )
        res = post(get_conf('host', 'widgt_domain') + url, file=files, headers=headers,verify=False)
        r = json.loads(res.text)
        header = dict(res.headers)
        allure.attach(
            body="response-headers\n:{}\n\nresponse-body\n:{}".format(header,r),
            name="返回参数",
            attachment_type=allure.attachment_type.TEXT
        )
    return r
def post_phone(url,parameters=None,authorization=None):
    '''请求手机接口'''
    # 禁用警告
    requests.packages.urllib3.disable_warnings()
    timestamp = get_cur_time_ms()

    headers = {
        "User-Agent": "Mozilla/5.0 (iPhone; CPU iPhone OS 16_3_1 like Mac OS X) AppleWebKit/605.1.15 (KHTML, like Gecko) Version/16.3 Mobile/15E148 Safari/604.1",
        "Content-Type": "application/json;charset=UTF-8",
        "Mchno": get_conf('blockchain','advance_mch_no'),  # 暂时写死
        "Programno": get_conf('blockchain','advance_program_No'),  # 暂时写死
        "Authorization":authorization,
        "x-appversion":"zkserapi_1.0.0",
        "x-timestamp":str(timestamp),
        "X-Signature":calcSignature(json.dumps(parameters).encode('utf8'), timestamp)
    }
    if 'login' not in url:
        headers['Authorization'] = get_conf('token','wg_token')
    else:
        pass
    with allure.step(url):
        allure.attach(
            body="url\n{}\n\nheaders\n{}\n\nparameters\n{}\n".format(url, str(headers),str(parameters)),
            name="请求参数",
            attachment_type=allure.attachment_type.TEXT
        )
        res = post(get_conf('host', 'widgt_domain') + url, json=parameters, headers=headers,verify=False)
        r = json.loads(res.text)
        header = dict(res.headers)
        allure.attach(
            body="response-headers\n:{}\n\nresponse-body\n:{}".format(header, r),
            name="返回参数",
            attachment_type=allure.attachment_type.TEXT
        )
    return r
def post_phone_file(url,file_obj=None,authorization=None):
    '''请求手机接口'''
    # 禁用警告
    requests.packages.urllib3.disable_warnings()
    # 生成一个10位的整数
    # ten_digit_number = str(random.randint(1000000000, 9999999999))

    headers = {
        "User-Agent": "Mozilla/5.0 (iPhone; CPU iPhone OS 16_3_1 like Mac OS X) AppleWebKit/605.1.15 (KHTML, like Gecko) Version/16.3 Mobile/15E148 Safari/604.1",
        # "Content-Type": "multipart/form-data;",
        # "Content-Disposition":'form-data; name="file"; filename="threshold-encrypted.json"',
        "Mchno": get_conf('blockchain','advance_mch_no'),  # 暂时写死
        "Programno": get_conf('blockchain','advance_program_No'),  # 暂时写死
        "Authorization":authorization,
        # "x-appversion":"zkserapi_1.0.0",
        # "x-timestamp":str(timestamp),
        "X-Test":str(True)
        # "sec-fetch-mode":"cors",
        # "accept-encoding": "gzip"
    }
    # req = requests.Request(method='post', files=file_obj, url=get_conf('host', 'widgt_domain') + url).prepare()
    # headers["X-Signature"] = calcSignature(req.body, timestamp)
    # req.headers.update(headers)
    if 'login' not in url:
        headers['Authorization'] = get_conf('token','wg_token')
    else:
        pass
    with allure.step(url):
        allure.attach(
            body="url\n{}\n\nheaders\n{}\n\n".format(url, str(headers)),
            name="请求参数",
            attachment_type=allure.attachment_type.TEXT
        )
        # file = pickle.dumps(file_obj)
        # write_json(file, 'savepointc')
        # with open('D:\\zkme_autotest\\zkme_auto_test_dev\\zkme_auto_test\\data\\savepointc_1.txt', 'w') as file1:
        #     file1.write(f'{file_obj}\n')
        #     # file = file_obj.encode('utf-8')
        # print('file_obj',type(file_obj))
        res = post(get_conf('host', 'widgt_domain') + url, files=file_obj, headers=headers,verify=False)
        print('res-headers',res.headers)
        r = json.loads(res.text)
        header = dict(res.headers)
        allure.attach(
            body="response-headers\n:{}\n\nresponse-body\n:{}".format(header, r),
            name="返回参数",
            attachment_type=allure.attachment_type.TEXT
        )
    return r

def post_ds(url,parameters=None,version='advance'):
    '''请求web接口'''
    from api.dashboard.log_in_dashboard import login_ds
    requests.packages.urllib3.disable_warnings()
    timestamp = get_cur_time_ms()

    headers = {
        "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/124.0.0.0 Safari/537.36",
        "Content-Type": "application/json;charset=UTF-8",
        # "Mchno":get_conf('mch_info','mch_no','blockchain_config'),
        # "Itoken":get_conf('dashboard_user_info','iToken','blockchain_config'),
        "x-appversion": "zkserapi_1.0.0",
        "x-timestamp": str(timestamp),
        "X-Signature": calcSignature(json.dumps(parameters).encode('utf8'), timestamp)
    }
    if version in ['standard','std']:
        headers['Mchno'] = get_conf('mch_info','mch_no_std','blockchain_config')
        headers['Itoken'] = get_conf('dashboard_user_info','itoken_std','blockchain_config')
    elif version in ['advance','adv']:
        headers['Mchno'] = get_conf('mch_info', 'mch_no', 'blockchain_config')
        headers['Itoken'] = get_conf('dashboard_user_info', 'itoken', 'blockchain_config')
    elif version in ['simple','spl']:
        headers['Mchno'] = get_conf('mch_info', 'mch_no', 'blockchain_config')
        headers['Itoken'] = get_conf('dashboard_user_info', 'itoken_spl', 'blockchain_config')
    else:
        pass

    with allure.step(url):
        allure.attach(
            body="url\n{}\n\nheaders\n{}\n\nparameters\n{}\n".format(url, str(headers), str(parameters)),
            name="请求参数",
            attachment_type=allure.attachment_type.TEXT
        )
        res = post(get_conf('host', 'dashboard_domain') + url, json=parameters, headers=headers, verify=False)
        header = dict(res.headers)
        print('Response hearders:',header)
        if res.status_code==401 and version in ['advance','adv']:
            token = login_ds()
            headers['Itoken'] = token
            res = post(get_conf('host', 'dashboard_domain') + url, json=parameters, headers=headers, verify=False)
            r = json.loads(res.text)
            header = dict(res.headers)
        elif res.status_code==401 and version in ['standard','std']:
            # email = get_conf('mch_info', 'email_std', 'blockchain_config')
            # email_pw = get_conf('mch_info', 'email_std_pw', 'blockchain_config')
            token = login_ds(kyc_versions='std')
            headers['Itoken'] = token
            res = post(get_conf('host', 'dashboard_domain') + url, json=parameters, headers=headers, verify=False)
            r = json.loads(res.text)
            header = dict(res.headers)
        else:
            r = json.loads(res.text)
        print(f'{url}==response==>',r)
        allure.attach(
            body="response-headers\n:{}\n\nresponse-body\n:{}".format(header,r),
            name="返回参数",
            attachment_type=allure.attachment_type.TEXT
        )
    return r


def get_ds(url,parameters=None,version='adv'):
    '''请求web接口'''
    from api.dashboard.log_in_dashboard import login_ds
    requests.packages.urllib3.disable_warnings()
    timestamp = get_cur_time_ms()
    headers = {
        "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/124.0.0.0 Safari/537.36",
        "Content-Type": "application/json;charset=UTF-8",
        "Mchno":get_conf('mch_info','mch_no','blockchain_config'),
        "Itoken":get_conf('dashboard_user_info','iToken','blockchain_config'),
        "x-appversion": "zkserapi_1.0.0",
        "x-timestamp": str(timestamp),
        "X-Signature": calcSignature(json.dumps(parameters).encode('utf8'), timestamp)
    }
    if version in ['standard', 'std']:
        headers['Mchno'] = get_conf('mch_info', 'mch_no_std', 'blockchain_config')
        headers['Itoken'] = get_conf('dashboard_user_info', 'itoken_std', 'blockchain_config')
    elif version in ['advance', 'adv']:
        headers['Mchno'] = get_conf('mch_info', 'mch_no', 'blockchain_config')
        headers['Itoken'] = get_conf('dashboard_user_info', 'itoken', 'blockchain_config')
    else:
        pass
    with allure.step(url):
        allure.attach(
            body="url\n{}\n\nheaders\n{}\n\nparameters\n{}\n".format(url, str(headers), str(parameters)),
            name="请求参数",
            attachment_type=allure.attachment_type.TEXT
        )
        res = get(get_conf('host', 'dashboard_domain') + url, params=parameters, headers=headers, verify=False)
        header = dict(res.headers)
        if res.status_code == 401 and version in ['advance','adv']:
            token = login_ds()
            headers['Itoken'] = token
            res = get(get_conf('host', 'dashboard_domain') + url, params=parameters, headers=headers, verify=False)
            r = json.loads(res.text)
            header = dict(res.headers)
        elif res.status_code == 401 and version in ['standard', 'std']:
            # email = get_conf('mch_info', 'email_std', 'blockchain_config')
            # email_pw = get_conf('mch_info', 'email_std_pw', 'blockchain_config')
            token = login_ds(kyc_versions='std')
            headers['Itoken'] = token
            res = get(get_conf('host', 'dashboard_domain') + url, json=parameters, headers=headers, verify=False)
            r = json.loads(res.text)
            header = dict(res.headers)
        else:
            r = json.loads(res.text)
        print(f'{url}==response==>',r)
        allure.attach(
            body="response-headers\n:{}\n\nresponse-body\n:{}".format(header,r),
            name="返回参数",
            attachment_type=allure.attachment_type.TEXT
        )
    return r

def put_ds(url, parameters=None, version='adv'):
    '''请求dashboard PUT接口'''
    from api.dashboard.log_in_dashboard import login_ds
    requests.packages.urllib3.disable_warnings()
    timestamp = get_cur_time_ms()

    headers = {
        "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/124.0.0.0 Safari/537.36",
        "Content-Type": "application/json;charset=UTF-8",
        "x-appversion": "zkserapi_1.0.0",
        "x-timestamp": str(timestamp),
        "X-Signature": calcSignature(json.dumps(parameters).encode('utf8'), timestamp)
    }
    if version in ['standard','std']:
        headers['Mchno'] = get_conf('mch_info','mch_no_std','blockchain_config')
        headers['Itoken'] = get_conf('dashboard_user_info','itoken_std','blockchain_config')
    elif version in ['advance','adv']:
        headers['Mchno'] = get_conf('mch_info', 'mch_no', 'blockchain_config')
        headers['Itoken'] = get_conf('dashboard_user_info', 'itoken', 'blockchain_config')
    elif version in ['simple','spl']:
        headers['Mchno'] = get_conf('mch_info', 'mch_no', 'blockchain_config')
        headers['Itoken'] = get_conf('dashboard_user_info', 'itoken_spl', 'blockchain_config')
    else:
        pass

    with allure.step(url):
        allure.attach(
            body="url\n{}\n\nheaders\n{}\n\nparameters\n{}\n".format(url, str(headers), str(parameters)),
            name="请求参数",
            attachment_type=allure.attachment_type.TEXT
        )
        res = put(get_conf('host', 'dashboard_domain') + url, json=parameters, headers=headers, verify=False)
        header = dict(res.headers)
        print('Response headers:', header)
        if res.status_code==401 and version in ['advance','adv']:
            token = login_ds()
            headers['Itoken'] = token
            res = put(get_conf('host', 'dashboard_domain') + url, json=parameters, headers=headers, verify=False)
            r = json.loads(res.text)
            header = dict(res.headers)
        elif res.status_code==401 and version in ['standard','std']:
            token = login_ds(kyc_versions='std')
            headers['Itoken'] = token
            res = put(get_conf('host', 'dashboard_domain') + url, json=parameters, headers=headers, verify=False)
            r = json.loads(res.text)
            header = dict(res.headers)
        else:
            r = json.loads(res.text)
        print(f'{url}==response==>', r)
        allure.attach(
            body="response-headers\n:{}\n\nresponse-body\n:{}".format(header, r),
            name="返回参数",
            attachment_type=allure.attachment_type.TEXT
        )
    return r

def post_ds_file(url, files=None, data=None, version='adv'):
    '''请求dashboard文件上传接口'''
    from api.dashboard.log_in_dashboard import login_ds
    requests.packages.urllib3.disable_warnings()
    timestamp = get_cur_time_ms()

    # 使用与成功请求相似的headers
    headers = {
        'accept': 'application/json, text/plain, */*',
        'accept-language': 'zh-CN,zh;q=0.9,en-US;q=0.8,en;q=0.7,fr-FR;q=0.6,fr;q=0.5,ar-EG;q=0.4,ar;q=0.3,ja-JP;q=0.2,ja;q=0.1,ru-RU;q=0.1,ru;q=0.1',
        'cache-control': 'no-cache',
        'origin': 'https://test-web.zk.me',
        'pragma': 'no-cache',
        'priority': 'u=1, i',
        'referer': 'https://test-web.zk.me/',
        'sec-ch-ua': '"Not;A=Brand";v="99", "Google Chrome";v="139", "Chromium";v="139"',
        'sec-ch-ua-mobile': '?0',
        'sec-ch-ua-platform': '"Windows"',
        'sec-fetch-dest': 'empty',
        'sec-fetch-mode': 'cors',
        'sec-fetch-site': 'same-site',
        'timestamp': str(timestamp),
        'user-agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/139.0.0.0 Safari/537.36',
        'x-appversion': 'zkserapi_1.0.0',
        'x-timestamp': str(timestamp-12),  # 模拟成功请求中的时间差
        'x-test': 'true',  # 添加测试标识，跳过签名验证
    }
    
    # 添加认证信息
    if version in ['standard','std']:
        headers['mchno'] = get_conf('mch_info','mch_no_std','blockchain_config')
        headers['itoken'] = get_conf('dashboard_user_info','itoken_std','blockchain_config')
    elif version in ['advance','adv']:
        headers['mchno'] = get_conf('mch_info', 'mch_no', 'blockchain_config')
        headers['itoken'] = get_conf('dashboard_user_info', 'itoken', 'blockchain_config')
    elif version in ['simple','spl']:
        headers['mchno'] = get_conf('mch_info', 'mch_no', 'blockchain_config')
        headers['itoken'] = get_conf('dashboard_user_info', 'itoken_spl', 'blockchain_config')
    
    # 文件上传时不计算签名，让网关白名单处理或跳过签名验证
    # 根据服务端代码，multipart/form-data的签名计算比较复杂
    # 先尝试不设置签名，让请求走白名单逻辑
    
    # 如果需要签名，应该基于完整的multipart内容计算
    # 暂时不设置x-signature，观察是否能走白名单路径

    with allure.step(url):
        allure.attach(
            body="url\n{}\n\nheaders\n{}\n\ndata\n{}\n\nfiles\n{}\n".format(url, str(headers), str(data), str(files)),
            name="请求参数",
            attachment_type=allure.attachment_type.TEXT
        )
        print('文件上传请求详情:')
        print(f'URL: {get_conf("host", "dashboard_domain") + url}')
        print(f'Headers: {headers}')
        print(f'Files: {[f[0] for f in files] if files else None}')
        
        # 使用与成功请求相同的格式：data=payload (空字典), files=files
        res = post(get_conf('host', 'dashboard_domain') + url, headers=headers, data=data or {}, files=files, verify=False)
        header = dict(res.headers)
        print(f'Response status: {res.status_code}')
        print(f'Response headers: {header}')
        print(f'Response text: {res.text}')
        
        # 文件上传不自动重新登录，避免调用nest接口
        if res.status_code == 401:
            print(f"❌ 文件上传遇到401认证错误")
            print(f"当前使用的认证信息:")
            print(f"  - itoken: {headers.get('itoken', 'N/A')}")
            print(f"  - mchno: {headers.get('mchno', 'N/A')}")
            print(f"  - x-signature: {headers.get('x-signature', 'N/A')}")
            print(f"建议检查:")
            print(f"  1. 登录状态是否有效")
            print(f"  2. 配置文件中的认证信息是否正确")
            print(f"  3. 签名计算是否正确")
        
        r = json.loads(res.text)
        print(f'{url} ==response==> {r}')
        allure.attach(
            body="response-headers\n:{}\n\nresponse-body\n:{}".format(header, r),
            name="返回参数",
            attachment_type=allure.attachment_type.TEXT
        )
    return r

def post_block_chain(url,parameters):
    '''请求区块链接口'''
    requests.packages.urllib3.disable_warnings()
    headers = {
        "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/124.0.0.0 Safari/537.36",
        "Content-Type": "application/json;charset=UTF-8"
    }
    res = post(url, json=parameters, headers=headers,verify=False)
    r = json.loads(res.text)
    return r



def post_app(url,parameters):
    '''请求区块链接口'''
    requests.packages.urllib3.disable_warnings()
    headers = {
        "User-Agent": "Mozilla/5.0 (iPhone; CPU iPhone OS 16_3_1 like Mac OS X) AppleWebKit/605.1.15 (KHTML, like Gecko) Version/16.3 Mobile/15E148 Safari/604.1",
        "Content-Type": "application/json;charset=UTF-8"
    }
    res = post(url, json=parameters, headers=headers,verify=False)
    r = json.loads(res.text)
    return r
# if __name__=='__main__':
#     post_wg()

def post_byteme(url,parameters,token=''):
    '''请求web接口'''
    timestamp = get_cur_time_ms()
    requests.packages.urllib3.disable_warnings()
    headers = {
        "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/124.0.0.0 Safari/537.36",
        "Content-Type": "application/json;charset=UTF-8",
        "Authorization":token,
        "x-appversion":"zkserapi_1.0.0",
        "x-timestamp":str(timestamp),
        "X-Signature":calcSignature(json.dumps(parameters).encode('utf8'), timestamp)
    }
    with allure.step(url):
        allure.attach(
            body="url\n{}\n\nheaders\n{}\n\nparameters\n{}\n".format(url, str(headers),str(parameters)),
            name="请求参数",
            attachment_type=allure.attachment_type.TEXT
        )
        res = post(get_conf('host','byteme_domain')+url, json=parameters,headers=headers,verify=False)
        r = json.loads(res.text)
        header = dict(res.headers)
        allure.attach(
            body="response-headers\n:{}\n\nresponse-body\n:{}".format(header, r),
            name="返回参数",
            attachment_type=allure.attachment_type.TEXT
        )
    return r

def post_guest(url, parameters=None, token=None, mch_no=None):
    '''请求guest钱包登录接口 - POST'''
    requests.packages.urllib3.disable_warnings()
    timestamp = get_cur_time_ms()
    
    # 根据是否有参数决定签名内容
    if parameters:
        sign_content = json.dumps(parameters).encode('utf8')
    else:
        sign_content = b''
    
    headers = {
        "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/142.0.0.0 Safari/537.36",
        "lang": "en",
        "x-appversion": "zkserapi_1.0.0",
        "x-timestamp": str(timestamp),
        "X-Signature": calcSignature(sign_content, timestamp)
    }
    
    if mch_no:
        headers['Mchno'] = mch_no
    else:
        headers['Mchno'] = get_conf('guest_info', 'mch_no', 'blockchain_config') if get_conf('guest_info', 'mch_no', 'blockchain_config') else ''
    
    if token:
        headers['Authorization'] = token
    else:
        if 'login' not in url:
            headers['Authorization'] = get_conf('token', 'guest_token')
        else:
            headers['Authorization'] = ''
    
    with allure.step(url):
        allure.attach(
            body="url\n{}\n\nheaders\n{}\n\nparameters\n{}\n".format(url, str(headers), str(parameters)),
            name="请求参数",
            attachment_type=allure.attachment_type.TEXT
        )
        
        # 根据是否有参数决定请求方式
        if parameters:
            headers["Content-Type"] = "application/json;charset=UTF-8"
            res = post(get_conf('host', 'widgt_domain') + url, json=parameters, headers=headers, verify=False)
        else:
            res = post(get_conf('host', 'widgt_domain') + url, headers=headers, verify=False)
        
        r = json.loads(res.text)
        header = dict(res.headers)
        print('header===>', header)
        allure.attach(
            body="response-headers\n:{}\n\nresponse-body\n:{}".format(header, r),
            name="返回参数",
            attachment_type=allure.attachment_type.TEXT
        )
        print(f'{url}==response==>', r)
    return r

def get_guest(url, parameters=None, token=None, mch_no=None):
    '''请求guest钱包登录接口 - GET'''
    requests.packages.urllib3.disable_warnings()
    timestamp = get_cur_time_ms()
    headers = {
        "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/142.0.0.0 Safari/537.36",
        "Content-Type": "application/json;charset=UTF-8",
        "lang": "en",
        "x-appversion": "zkserapi_1.0.0",
        "x-timestamp": str(timestamp),
        "X-Signature": calcSignature(json.dumps(parameters).encode('utf8') if parameters else b'', timestamp)
    }
    if mch_no:
        headers['Mchno'] = mch_no
    else:
        headers['Mchno'] = get_conf('guest_info', 'mch_no', 'blockchain_config') if get_conf('guest_info', 'mch_no', 'blockchain_config') else ''
    if token:
        headers['Authorization'] = token
    else:
        headers['Authorization'] = get_conf('token', 'guest_token')
    with allure.step(url):
        allure.attach(
            body="url\n{}\n\nheaders\n{}\n\nparameters\n{}\n".format(url, str(headers), str(parameters)),
            name="请求参数",
            attachment_type=allure.attachment_type.TEXT
        )
        res = get(get_conf('host', 'widgt_domain') + url, params=parameters, headers=headers, verify=False)
        r = json.loads(res.text)
        header = dict(res.headers)
        print('header===>', header)
        allure.attach(
            body="response-headers\n:{}\n\nresponse-body\n:{}".format(header, r),
            name="返回参数",
            attachment_type=allure.attachment_type.TEXT
        )
        print(f'{url}==response==>', r)
    return r