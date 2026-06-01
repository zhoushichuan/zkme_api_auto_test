import csv
import json
import time
from datetime import datetime

from requests import post,get

from common.handle_redis import read_redis
from common.handle_ini import set_conf, get_conf
from common.handle_time import get_cur_time_ms
from common.handle_yaml import get_yaml_config
from common.http_utils import post_nest, post_web, post_wg
import requests

from common.req2test import calcSignature


def check_email(email):
    '''checkEmail接口封装'''
    # 请求数据
    data = {
        'email': email
    }
    # 请求接口
    res = post_wg(get_yaml_config('widget', 'checkEmail'), data)
    return res
def send_digits(email):
    '''调用sendDigits接口封装'''
    # 请求数据
    data = {
        'email': email
    }
    # 请求接口
    res = post_nest(get_yaml_config('nest', 'sendDigits'), data)
    print('发送的验证码:',res)
    return res
def verify_Digits(email,digits):
    '''调用verifyDigits接口封装'''
    # 请求数据
    data = {"email": email, "digits": digits}
    # 请求接口
    res = post_nest(get_yaml_config('nest', 'verifyDigits'), data)
    print('res:',res)
    return res
def sign_In_With_custom_token(customtoken):
    '''调用谷歌的signInWithCustomToken接口封装'''
    # 请求数据
    url = 'https://identitytoolkit.googleapis.com/v1/accounts:signInWithCustomToken?key=YOUR_GOOGLE_API_KEY'
    headers = {
        "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/124.0.0.0 Safari/537.36",
        "Content-Type": "application/json;charset=UTF-8"
    }
    data = {
        'returnSecureToken':'true',
        'token': customtoken
    }
    # 请求接口
    res = post(url, json=data,headers=headers,verify=False)
    r = json.loads(res.text)
    #打印idToken
    print('idToken==>>',r['idToken'])
    return r
def accounts_sign_in_with_Idp():
    ''''''
    url = 'https://identitytoolkit.googleapis.com/v1/accounts:signInWithIdp?key=YOUR_GOOGLE_API_KEY'
    headers = {
        "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/124.0.0.0 Safari/537.36",
        "Content-Type": "application/json;charset=UTF-8"
    }
    data= {'requestUri': "https://test-auth.zk.me/__/auth/handler?state=AMbdmDliXsWTlrS0khN4NGi2c7blCEg2dC7n0hwCpJVgeCyT6WXAVk2gOenZpfwkVq1XYQYrnSrhQUfeSWeWQuBwQ103Qsrs0Azi1rQ9rKdBSLRuFNrkhAHGRLv4dwy4AG7Sc1dTc5FgIH0X1daEqDiknaG5RlUznN7O3Dp5dgnJe1Bqbu19_A0NAzsUPKu7wXBT-gj2RA_UqiJG5rxpGj05bR2OJYiswPrA_TxEaMFKY1x133nuPrDnUhUcUu5KTjmfEE83JXtN3Ewv3PmG-PRqHtl2a184_j72eex-rj9psLfhe93YW6P9&code=4%2F0ATx3LY6Qg2_ZulVFMV7mnQbLid68aixU8coBepzyDjF4Gsm6T6lm1sg783RcaQpp5OCAZA&scope=email%20profile%20https%3A%2F%2Fwww.googleapis.com%2Fauth%2Fuserinfo.email%20https%3A%2F%2Fwww.googleapis.com%2Fauth%2Fuserinfo.profile%20openid&authuser=0&prompt=none",
           'returnIdpCredential': True,
           'returnSecureToken': True,
           'sessionId': "lIxd4vPzvRpp6ccgeEpvKXOTcEg"
           }
    # 请求接口
    res = post(url, json=data,headers=headers, verify=False)
    r = json.loads(res.text)
    # 打印idToken
    print('===accounts_sign_in_with_Idp==>>', r)
def google_projects():
    '''调用谷歌的signInWithCustomToken接口封装'''
    # 请求数据
    url = 'https://identitytoolkit.googleapis.com/v1/projects?key=YOUR_GOOGLE_API_KEY'
    headers = {
        "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/124.0.0.0 Safari/537.36",
        "Content-Type": "application/json;charset=UTF-8"
    }
    # 请求接口
    res = get(url, headers=headers,verify=False)
    r = json.loads(res.text)
    #打印idToken
    print('===google_projects==>>',r)
    return r
def google_get_project_config():
    '''调用谷歌的get_project_config接口封装'''
    # 请求数据
    #获取当前时间戳
    cur_time = get_cur_time_ms()
    url = f'https://www.googleapis.com/identitytoolkit/v3/relyingparty/getProjectConfig?key=YOUR_GOOGLE_API_KEY&cb={cur_time}'
    headers = {
        "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/124.0.0.0 Safari/537.36",
        "Content-Type": "application/json;charset=UTF-8"
    }
    # 请求接口
    res = get(url, headers=headers,verify=False)
    r = json.loads(res.text)
    #打印idToken
    print('===get_project_config==>>',r)
    return r



def lookup(idtoken):
    '''调用谷歌的signInWithCustomToken接口封装'''
    # 请求数据
    url = 'https://identitytoolkit.googleapis.com/v1/accounts:lookup?key=YOUR_GOOGLE_API_KEY'
    headers = {
        "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/124.0.0.0 Safari/537.36",
        "Content-Type": "application/json;charset=UTF-8"
    }
    data = {
        # 'returnSecureToken':'true',
        'idToken': idtoken
    }
    # 请求接口
    res = post(url, json=data,headers=headers,verify=False)
    r = json.loads(res.text)
    return r
def access_token():
    '''获取access_token'''
    #请求数据
    data = {"appId":get_conf('mch_info', 'mch_no', 'blockchain_config'),"apiKey":get_conf('blockchain','advance_api_key'),"apiModePermission":0,"lv":1}
    #请求接口
    res = post_nest(get_yaml_config('nest','get'),data)
    print('accessToken:==>',res)
    return res['data']['accessToken']
def wg_login(idToken,acc_token,mch_no=None):
    '''调用login接口封装'''
    #请求数据
    if mch_no==None:
        data = {
            'idToken':idToken,
            'accessToken':acc_token,
            'isAuthedPolicy': False,
            'mchNo':get_conf('mch_info', 'mch_no', 'blockchain_config'),
        }
    else:
        data = {
            'idToken': idToken,
            'accessToken': acc_token,
            'isAuthedPolicy': False,
            'mchNo': mch_no,
        }

    print('data==>',data)
    #请求接口
    res = post_wg(get_yaml_config('widget','login'),data)
    print('wg_login===>',res)
    # 把token写入配置文件
    if res['code'] == 80000000:
        set_conf('token', 'wg_token', res['data']['token'])
        return res
    else:
        return res

#获取zkme_web的token
def get_wg_login_token_by_email(email,mch_no=None,program_no=None):
    '''邮箱登录'''
    try:
        #1.调用check_email方法校验邮箱
        check_email(email)
        #2.调用send_digits方法发送验证码
        digit = read_redis(2, 'VERIFY_DIGITS_'+email)
        if digit is None:
            r = send_digits(email)
            if r['code'] == 80000000:
                # 读取最新的验证码
                digit = read_redis(2, 'VERIFY_DIGITS_'+email)
        # 3.调用verify_Digits方法校验验证码并获取customToken
        time.sleep(1)
        r = verify_Digits(email,digit)
        customToken = r['data']['customToken']
        # #4.调用sign_In_With_custom_token方法签名customToken
        r = sign_In_With_custom_token(customToken)
        idToken = r['idToken']
        #把idToken写入ini文件
        set_conf('token', 'web_id_token', idToken)
        #5.调用lookup接口校验token
        lookup(idToken)
        #6.调用access_token接口获取token
        acc_token = access_token()
        # 把idToken写入ini文件
        set_conf('token', 'wg_acc_token', acc_token)
        #6.调用login接口获取最终的web token
        r = wg_login(idToken,acc_token)
        token = r['data']['token']
        print('token==>>',token)
        if token:
            #把token和zkmeid写入配置文件
            set_conf('token','wg_token',token)
        else:
            pass
        return token
    except Exception as e:
        print('获取login token发生异常!','异常信息==>>',e)

def get_wg_login_token_by_google():
    '''google登录'''


def get_batch_widget_token_by_email():
    '''批量获取widget token'''
    
    # CSV文件路径
    csv_file_path = r"D:\工作\presure_test\getUserInfo性能基线测试\widget_user_info1.csv"
    
    print(f"开始处理CSV文件: {csv_file_path}")
    print("-" * 80)
    
    try:
        # 1. 读取CSV文件所有数据（优先使用utf-8-sig，失败则回退到gbk）
        rows = []

        def _read_csv_with_encoding(encoding: str):
            """按指定编码读取CSV并返回(fieldnames, rows)。"""
            local_rows = []
            with open(csv_file_path, 'r', newline='', encoding=encoding) as f:
                reader = csv.DictReader(f)
                local_fieldnames = reader.fieldnames

                # 确保widget_token字段存在
                if 'widget_token' not in local_fieldnames:
                    local_fieldnames = list(local_fieldnames) + ['widget_token']

                for r in reader:
                    local_rows.append(r)
            return local_fieldnames, local_rows

        try:
            # 先尝试按 utf-8-sig 编码读取
            fieldnames, rows = _read_csv_with_encoding('utf-8-sig')
        except UnicodeDecodeError as e:
            # 如果utf-8-sig解码失败，多半是GBK/ANSI编码，回退到gbk
            print(f"使用 utf-8-sig 编码读取CSV失败: {e}")
            print("尝试使用 gbk 编码重新读取 CSV 文件...")
            fieldnames, rows = _read_csv_with_encoding('gbk')
        
        print(f"成功读取 {len(rows)} 条数据")
        print(f"字段列表: {fieldnames}")
        print("-" * 80)
        
        # 2. 遍历每一行，获取token
        success_count = 0
        fail_count = 0
        
        for index, row in enumerate(rows, 1):
            email = row.get('email', '').strip()
            mch_no = row.get('mch_no', '').strip()
            kyc_program_id = row.get('kyc_program_id', '').strip()
            
            # 跳过空邮箱
            if not email:
                print(f"[{index}/{len(rows)}] 跳过空邮箱行")
                row['widget_token'] = ''
                continue
            try:
                print(f"[{index}/{len(rows)}] 正在获取 {email} 的token...", end=' ')
                
                # 调用方法获取token
                token = get_wg_login_token_by_email(
                    email=email,
                    mch_no=mch_no if mch_no else None,
                    program_no=kyc_program_id if kyc_program_id else None
                )
                
                if token:
                    row['widget_token'] = token
                    success_count += 1
                    print(f"✓ 成功")
                else:
                    # 遇到获取 token 失败，记录错误并中断后续处理
                    row['widget_token'] = 'ERROR: Token为空'
                    fail_count += 1
                    print(f"✗ 失败 (Token为空)，停止后续获取")
                    break
                
                # 添加短暂延迟，避免请求过快
                time.sleep(0.5)
                
            except Exception as e:
                # 遇到异常，记录错误并中断后续处理
                error_msg = f"ERROR: {str(e)}"
                row['widget_token'] = error_msg
                fail_count += 1
                print(f"✗ 异常: {e}，停止后续获取")
                break
        
        # 3. 将更新后的数据写回CSV文件
        with open(csv_file_path, 'w', newline='', encoding='utf-8-sig') as f:
            writer = csv.DictWriter(f, fieldnames=fieldnames)
            writer.writeheader()
            writer.writerows(rows)
        
        # 4. 打印统计信息
        print("-" * 80)
        print(f"\n执行完成！")
        print(f"  成功: {success_count} 个")
        print(f"  失败: {fail_count} 个")
        print(f"  总计: {len(rows)} 个")
        print(f"\ntoken已写入文件: {csv_file_path}")
        
    except FileNotFoundError:
        print(f"错误: 找不到文件 {csv_file_path}")
        print("请检查文件路径是否正确！")
    except Exception as e:
        print(f"处理CSV文件时发生错误: {e}")
        import traceback
        traceback.print_exc()


if __name__=="__main__":
    get_batch_widget_token_by_email()
