import csv
import json
import time

from requests import post

from common.generate_random_data import generate_random_string_v1
from common.handle_redis import read_redis
from common.handle_ini import set_conf, get_conf
from common.handle_yaml import get_yaml_config
from common.http_utils import post_nest, post_web, post_zkme_app
from common import consts




def check_email(email):
    '''调用checkEmail接口封装'''
    # 请求数据
    data = {
        'email': email
    }
    # 请求接口
    res = post_zkme_app(get_yaml_config('web', 'checkEmail'), data)
    return res
def send_digits(email):
    '''调用sendDigits接口封装'''
    # 请求数据
    data = {
        'email': email
    }
    # 请求接口
    res = post_nest(get_yaml_config('nest', 'sendDigits'), data)
    return res
def verify_Digits(email):
    '''调用verifyDigits接口封装'''
    digits = read_redis(2, 'VERIFY_DIGITS_'+email)
    if digits is None:
        # 重新发送验证码
        res = send_digits(email)
        digits = read_redis(2, 'VERIFY_DIGITS_'+email)
        if res['code'] == 80000000:
            # 请求数据
            data = {"email": email, "digits": digits}
            # 请求接口
            res = post_nest(get_yaml_config('nest', 'verifyDigits'), data)
            print('res:',res)
            return res
    else:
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
    res = post(url, json=data,headers=headers)
    r = json.loads(res.text)
    #打印idToken
    print('idToken==>>',r['idToken'])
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
        'idToken': idtoken
    }
    # 请求接口
    res = post(url, json=data,headers=headers)
    r = json.loads(res.text)
    return r

def zkme_app_login(idToken):
    '''调用login接口封装'''
    #请求数据
    data = {
        'idToken':idToken,
        'domainName':generate_random_string_v1(),
        'isAuthedPolicy':False
    }
    #请求接口
    res = post_zkme_app(get_yaml_config('app','login'),data)
    return res

#获取zkme_web的token
def get_app_login_token(email):
    '''获取zkme web的token'''
    try:
        #1.调用check_email方法校验邮箱
        check_email(email)
        #2.调用send_digits方法发送验证码
        send_digits(email)
        # 3.调用verify_Digits方法校验验证码并获取customToken
        time.sleep(1)
        r = verify_Digits(email)
        customToken = r['data']['customToken']
        # #4.调用sign_In_With_custom_token方法签名customToken
        r = sign_In_With_custom_token(customToken)
        idToken = r['idToken']
        #把idToken写入ini文件
        set_conf('token', 'app_id_token', idToken)
        #5.调用lookup接口校验token
        lookup(idToken)
        #6.调用login接口获取最终的zkme app token
        r = zkme_app_login(idToken)
        print("r",r)
        token = r['data']['token']
        print('token==>>',token)
        #把token写入配置文件
        set_conf('token','app_token',token)
        consts.Logintoken.update({"Authorization":token})
        return token
    except Exception as e:
        print('获取login token发生异常!','异常信息==>>',e)

def get_batch_app_token_by_email():
    '''批量获取app  token'''
    # CSV文件路径
    csv_file_path = r"D:\工作\presure_test\getUserInfo性能基线测试\app_user_info1.csv"

    print(f"开始处理CSV文件: {csv_file_path}")
    print("-" * 80)

    try:
        # 1. 读取CSV文件所有数据
        rows = []
        with open(csv_file_path, 'r', newline='', encoding='utf-8-sig') as f:
            reader = csv.DictReader(f)
            fieldnames = reader.fieldnames

            # 确保widget_token字段存在
            if 'app_token' not in fieldnames:
                fieldnames = list(fieldnames) + ['app_token']

            for row in reader:
                rows.append(row)

        print(f"成功读取 {len(rows)} 条数据")
        print(f"字段列表: {fieldnames}")
        print("-" * 80)

        # 2. 遍历每一行，获取token
        success_count = 0
        fail_count = 0

        for index, row in enumerate(rows, 1):
            email = row.get('email', '').strip()
            # 跳过空邮箱
            if not email:
                print(f"[{index}/{len(rows)}] 跳过空邮箱行")
                row['app_token'] = ''
                continue
            try:
                print(f"[{index}/{len(rows)}] 正在获取 {email} 的token...", end=' ')

                # 调用方法获取token
                token = get_app_login_token(
                    email=email
                )

                if token:
                    row['app_token'] = token
                    success_count += 1
                    print(f"✓ 成功")
                else:
                    # 遇到获取 token 失败，记录错误并中断后续处理
                    row['app_token'] = 'ERROR: Token为空'
                    fail_count += 1
                    print(f"✗ 失败 (Token为空)，停止后续获取")
                    break

                # 添加短暂延迟，避免请求过快
                time.sleep(0.5)

            except Exception as e:
                # 遇到异常，记录错误并中断后续处理
                error_msg = f"ERROR: {str(e)}"
                row['app_token'] = error_msg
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
    get_batch_app_token_by_email()
    # verify_Digits('zhoushichuan@zkme.xyz')
