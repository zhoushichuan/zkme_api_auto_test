import base64

from api.dashboard.log_in_dashboard import logout_dashboard, login_ds
from api.dashboard.register_dashboard import register_dashboard
from common.block_chain.P_256_encrypt import encrypt_private_key
from common.handle_ini import get_conf
from common.handle_mysql import HandleMysql
from common.handle_yaml import get_yaml_config
from common.http_utils import post_nest


def assign_kyc_permissions(kyc_versions='adv'):
    '''分配kyc advance权限'''
    if kyc_versions in ['adv','advance']:
        mch_no = get_conf('mch_info', 'mch_no', 'blockchain_config')
        # mch_no = 'M2024071838306464364437475097735'
    elif kyc_versions in ['std','standard']:
        mch_no = get_conf('mch_info', 'mch_no_std', 'blockchain_config')
        # 更新KYC版本为standard版本
        sql = f"UPDATE zkme.mch_info SET `level` = 1 WHERE mch_no = '{mch_no}';"
        HandleMysql('test', 'zkme').execute_sql(sql)
    elif kyc_versions in ['spl','simple']:
        mch_no = get_conf('mch_info', 'mch_no_spl', 'blockchain_config')
        # 更新KYC版本为simple版本
        sql = f"UPDATE zkme.mch_info SET `level` = 2 WHERE mch_no = '{mch_no}';"
        HandleMysql('test', 'zkme').execute_sql(sql)
    else:
        pass
    #1.插表
    sql1 = f"INSERT INTO `zkme`.`mch_api_mode_permission`(`id`, `api_mode_permission`, `api_data_permission`, `api_is_sign`, `mch_no`, `create_time`, `update_time`) VALUES (null, 0, 0, 0, '{mch_no}', NOW(), NOW());"
    sql2 = f"INSERT INTO `zkme`.`mch_api_permission`(`mch_api_permission_id`, `api_permission_id`, `mch_no`, `create_time`, `update_time`) VALUES (null, 1, '{mch_no}', NOW(), NOW());"
    HandleMysql('test','zkme').execute_sql(sql1)
    HandleMysql('test','zkme').execute_sql(sql2)
    return True


def update_official_url(kyc_versions='adv'):
    '''生成api key'''
    #更新url
    data = {"urls":"https://testzk-popupdemo.bitkinetic.com/"}
    r = post_nest(get_yaml_config('nest','updateUrls'),data,kyc_versions)
    return r

def generate_api_key(kyc_versions='adv'):
    '''生成api key'''
    #更新url
    data = {}
    r = post_nest(get_yaml_config('nest','generate'),data,kyc_versions)
    return r
def generate_publickey():
    '''根据私钥生成公钥'''
    public_key = encrypt_private_key()
    return public_key.get('c1')
def generate_mch_private_key(kyc_versions='adv'):
    '''获取私钥'''
    data = {}
    #调用接口获取验证码
    r = post_nest(get_yaml_config('nest','get_mch_info'),data,kyc_versions)
    rand_digits = r['data'].get('randDigits')
    #将base64字符串转成原始字符串
    encoded_bytes = base64.b64encode(rand_digits.encode('latin1'))
    encoded_str = encoded_bytes.decode('utf-8').replace('\n', '')
    print('rand_digits',encoded_str,type(encoded_str))
    #调用接口更新商户配置信息
    #生成公钥
    public_key = generate_publickey()
    print('public_key==',public_key)
    data1 = {"publicKey":f"{public_key}","randDigits":f"{encoded_str}"}
    r = post_nest(get_yaml_config('nest','updateMchConfig'),data1,kyc_versions)
    # if r['']
    return {'encoded_str':encoded_str,'r':r}

def assign_permissions_to_mch(kyc_versions='adv'):
    '''给商户分配KYC权限'''
    #1.给商户分配KYC权限
    assign_kyc_permissions(kyc_versions)
    #2.重新登录dashboard
    logout_dashboard(kyc_versions)
    login_ds(kyc_versions)
    #3.更新official url
    update_official_url(kyc_versions)
    #4.生成api key
    generate_api_key(kyc_versions)
    #5.生成私钥
    generate_mch_private_key(kyc_versions)
    return True

def auto_generate_available_mch(kyc_versions='adv'):
    '''自动生成可用商户'''
    #注册商户号
    register_dashboard(kyc_versions)
    #分配权限
    assign_permissions_to_mch(kyc_versions)
    return True



if __name__=='__main__':
    # assign_kyc_permissions()
    # login_ds()
    # update_official_url()
    # generate_api_key()
    # generate_mch_private_key()
    # auto_generate_available_mch('adv')
    # auto_generate_available_mch('std')
    auto_generate_available_mch('adv')