import base64
import json

from faker import Faker

from common.aes_encrypt_decrypt_dashboard import aes_encrypt
from common.handle_ini import set_conf
from common.handle_mysql import HandleMysql
from common.handle_redis import read_redis, read_redis_new
from common.handle_yaml import get_yaml_config
from common.http_utils import post_nest
from common.random_email import generate_random_email


def generate_mch_register_info():
    '''生成注册信息'''
    #初始化实例,设置语言为英文
    fake = Faker('en_US')
    # 随机生成name
    full_name = fake.name()
    print(full_name)
    #随机生成company
    company_name = fake.company()
    print(company_name)
    #随机生成website
    website = 'www.'+fake.domain_name()
    print(website)
    # 随机生成邮箱
    email = generate_random_email()
    print(email)
    return {'full_name':full_name,'company_name':company_name,'website':website,'email':email}

def send_verify_email():
    '''发送验证码到邮箱'''
    info = generate_mch_register_info()
    # 请求数据
    email = info.get('email')
    data = {"name":info.get('full_name'),
            "company":info.get('company_name'),
            "website":info.get('website'),
            "email":email
            }
    # 请求接口
    res = post_nest(get_yaml_config('nest', 'sendVerifyEmail'), data)
    return email,res
def verify_link(email):
    '''检查验证码是否失效'''
    # 获取cacheKey
    cache_key = read_redis_new('2', 'REGISTER_VERIFY_LINK_'+email)
    #请求数据
    data = {"validationCode":cache_key.get('cacheKey')}
    res = post_nest(get_yaml_config('nest', 'verifyLink'), data)
    return res

def register(email,pwd='Auto_test123456',kyc_versions='adv'):
    '''注册dashboard'''
    # 获取cacheKey
    cache_key = read_redis_new('2', 'REGISTER_VERIFY_LINK_' + email)
    # 加密
    pwd_b64 = base64.b64encode(pwd.encode('utf-8'))
    pwd_str = pwd_b64.decode('utf-8')
    payload = {'pwd': pwd_str,
               'validationCode': cache_key.get('cacheKey')}
    payload_aes = aes_encrypt(json.dumps(payload))
    data = {"payload": payload_aes}
    # url = 'https://testzk-zkweb.bitkinetic.com/set-password/step2?validationCode=a0d9ec6e-191b-416e-a8c9-8681e32547ed'
    #调用注册接口进行注册
    res = post_nest(get_yaml_config('nest', 'register'), data,kyc_versions)
    return res
def register_dashboard(kyc_versions='adv',pwd='Auto_test123456'):
    '''注册dashboard'''
    email, res = send_verify_email()
    #验证验证码未过期
    verify_link(email)
    #注册
    r = register(email,pwd)
    if r.get('code')==80000000 and r.get('msg')=='success' and kyc_versions in ['adv','advance']:
        sql = f"select *  from zkme.mch_info where contact_email ='{email}';"
        mch_info = HandleMysql('test', 'zkme').query_sql(sql)
        print('mch_no',mch_info[0].get('mch_no'))
        set_conf('mch_info', 'mch_no', mch_info[0].get('mch_no'), 'blockchain_config')
        set_conf('mch_info', 'email', email, 'blockchain_config')
        set_conf('mch_info', 'email_pw', pwd, 'blockchain_config')
    elif r.get('code')==80000000 and r.get('msg')=='success' and kyc_versions in ['std','standard']:
        sql = f"select *  from zkme.mch_info where contact_email ='{email}';"
        mch_info = HandleMysql('test', 'zkme').query_sql(sql)
        print('mch_no', mch_info[0].get('mch_no'))
        set_conf('mch_info', 'mch_no_std', mch_info[0].get('mch_no'), 'blockchain_config')
        set_conf('mch_info', 'email_std', email, 'blockchain_config')
        set_conf('mch_info', 'email_std_pw', pwd, 'blockchain_config')
    elif r.get('code')==80000000 and r.get('msg')=='success' and kyc_versions in ['simple','spl']:
        sql = f"select *  from zkme.mch_info where contact_email ='{email}';"
        mch_info = HandleMysql('test', 'zkme').query_sql(sql)
        print('mch_no', mch_info[0].get('mch_no'))
        set_conf('mch_info', 'mch_no_spl', mch_info[0].get('mch_no'), 'blockchain_config')
        set_conf('mch_info', 'email_spl', email, 'blockchain_config')
        set_conf('mch_info', 'email_spl_pw', pwd, 'blockchain_config')
    else:
        pass
    return {"res":r,"email":email}


if __name__=='__main__':
    # email,res = send_verify_email()
    # verify_link(email)
    register_dashboard()