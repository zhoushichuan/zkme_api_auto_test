import random
import string
import requests

BASE_RANDOM_LOWERCASE_STR = "abcdefghijklmnopqrstuvwxyz1234567890"

# Guerrilla Mail 配置
GUERRILLA_API_URL = "https://www.guerrillamail.com/ajax.php"
GUERRILLA_API_TOKEN = "995f9222d7034ba74db8d16c6ebfa45f28fb525024895933c455c6ff89bca81d"
GUERRILLA_SITE = "guerrillamail.com"

# 全局变量存储当前session的邮箱信息
_guerrilla_session = {
    "email_user": None,
    "php_session_id": None
}


def generate_random_email(length=10):
    '''随机生成邮箱账号'''
    random_str = ""
    for _ in range(length):
        index = random.randint(0, len(BASE_RANDOM_LOWERCASE_STR) - 1)
        random_str += BASE_RANDOM_LOWERCASE_STR[index]
    random_email = 'shichuantest'+random_str+'@2925.com'
    print('random_email==>',random_email)
    return str(random_email)


def generate_random_string(length):
    '''生成随机字符串(包含数字+字母)'''
    # 定义可选择的字符集，包括字母和数字
    characters = string.ascii_letters + string.digits
    # 使用 random.choice 从字符集中随机选择字符，生成指定长度的字符串
    random_string = ''.join(random.choice(characters) for i in range(length))
    return random_string


def generate_guerrilla_email(prefix="autotest_", length=8):
    """
    使用 Guerrilla Mail API 生成临时邮箱
    
    :param prefix: 邮箱用户名前缀，默认 "autotest_"
    :param length: 随机字符串长度，默认 8
    :return: 完整邮箱地址，如 "autotest_abc123@guerrillamail.com"
    """
    global _guerrilla_session
    
    # 生成随机用户名
    random_suffix = ''.join(random.choices(string.ascii_lowercase + string.digits, k=length))
    email_user = f"{prefix}{random_suffix}"
    
    headers = {
        "accept": "application/json, text/javascript, */*; q=0.01",
        "accept-language": "en-GB,en;q=0.9,zh-CN;q=0.8,zh;q=0.7",
        "authorization": f"ApiToken {GUERRILLA_API_TOKEN}",
        "content-type": "application/x-www-form-urlencoded; charset=UTF-8",
        "origin": "https://www.guerrillamail.com",
        "referer": "https://www.guerrillamail.com/inbox",
        "user-agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/143.0.0.0 Safari/537.36",
        "x-requested-with": "XMLHttpRequest"
    }
    
    data = {
        "email_user": email_user,
        "lang": "en",
        "site": GUERRILLA_SITE,
        "in": " Set cancel"
    }
    
    try:
        response = requests.post(
            f"{GUERRILLA_API_URL}?f=set_email_user",
            headers=headers,
            data=data,
            timeout=30
        )
        
        result = response.json()
        print(f"Guerrilla Mail API Response: {result}")
        
        # 保存session信息用于后续释放
        _guerrilla_session["email_user"] = email_user
        
        # 从响应cookies中获取PHPSESSID
        if 'PHPSESSID' in response.cookies:
            _guerrilla_session["php_session_id"] = response.cookies['PHPSESSID']
        
        # 构建完整邮箱地址
        full_email = f"{email_user}@{GUERRILLA_SITE}"
        print(f"Generated Guerrilla Email: {full_email}")
        
        return full_email
        
    except Exception as e:
        print(f"Error generating Guerrilla email: {e}")
        # 如果API调用失败，回退到普通随机邮箱
        fallback_email = f"{email_user}@{GUERRILLA_SITE}"
        _guerrilla_session["email_user"] = email_user
        print(f"Using fallback email: {fallback_email}")
        return fallback_email


def release_guerrilla_email(email_user=None):
    """
    释放 Guerrilla Mail 邮箱
    
    :param email_user: 邮箱用户名（不含@domain），如果为None则使用全局存储的用户名
    :return: API响应
    """
    global _guerrilla_session
    
    # 使用传入的用户名或全局存储的用户名
    user = email_user or _guerrilla_session.get("email_user")
    
    if not user:
        print("No email user to release")
        return None
    
    # 如果传入的是完整邮箱，提取用户名部分
    if "@" in user:
        user = user.split("@")[0]
    
    headers = {
        "accept": "application/json, text/javascript, */*; q=0.01",
        "accept-language": "en-GB,en;q=0.9,zh-CN;q=0.8,zh;q=0.7",
        "authorization": f"ApiToken {GUERRILLA_API_TOKEN}",
        "content-type": "application/x-www-form-urlencoded; charset=UTF-8",
        "origin": "https://www.guerrillamail.com",
        "referer": "https://www.guerrillamail.com/inbox",
        "user-agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/143.0.0.0 Safari/537.36",
        "x-requested-with": "XMLHttpRequest"
    }
    
    data = {
        "site": GUERRILLA_SITE,
        "in": user
    }
    
    try:
        response = requests.post(
            f"{GUERRILLA_API_URL}?f=forget_me",
            headers=headers,
            data=data,
            timeout=30
        )
        
        result = response.json()
        print(f"Release Guerrilla Email Response: {result}")
        
        # 清理全局session信息
        _guerrilla_session["email_user"] = None
        _guerrilla_session["php_session_id"] = None
        
        return result
        
    except Exception as e:
        print(f"Error releasing Guerrilla email: {e}")
        return None


def get_current_guerrilla_email_user():
    """
    获取当前session的邮箱用户名
    
    :return: 邮箱用户名或None
    """
    return _guerrilla_session.get("email_user")


if __name__=="__main__":
    # generate_random_email(9)
    # 示例：生成一个长度为10的随机字符串
    # random_str = generate_random_string(10)
    # print(random_str)
    
    # 测试 Guerrilla Mail
    email = generate_guerrilla_email()
    print(f"Generated: {email}")
    
    # 测试释放邮箱
    # release_guerrilla_email()
