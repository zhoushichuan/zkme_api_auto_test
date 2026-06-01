from common.handle_ini import get_conf
from common.handle_yaml import get_yaml_config
from common.http_utils import post_wg


def get_qr_token():
    '''获取qr码token'''
    #请求数据
    data = {}
    #请求接口
    res = post_wg(get_yaml_config('widget','getQrCodeToken'),data)
    return res

def get_qr_status(qr_code_token):
    '''获取qr码 status '''
    #请求数据
    data = {"qrCodeToken":qr_code_token}
    #请求接口
    res = post_wg(get_yaml_config('widget','getQrCodeStatus'),data)
    print('=====qr_status=====',res)
    return res


def get_token_by_qr_code_token(qr_code_token):
    '''app扫二维码后进行自动登录'''
    #请求数据
    data = {"qrCodeToken":qr_code_token}
    #请求接口
    res = post_wg(get_yaml_config('widget','getTokenByQrCodeToken'),data)
    print(res)
    return res

if __name__=='__main__':
    qr_info = get_qr_token()
    print('qr_info',qr_info)
    token = qr_info['data']['qrCodeToken']
    get_qr_status(token)
    print('=====qr-token=====',token)