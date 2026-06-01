from api.widget.get_access_token import get_access_token
from common.handle_ini import get_conf
from common.handle_yaml import get_yaml_config
from common.http_utils import post_wg


def get_popup_token(mchNo,token,accessToken):
    '''get_popup_token接口封装'''
    #请求数据
    data = {"mchNo":mchNo,"token":token,"accessToken":accessToken}
    #请求接口
    res = post_wg(get_yaml_config('widget','getPopupToken'),data)
    return res

if __name__=='__main__':
    mch_no = get_conf('mch_info', 'mch_no', 'blockchain_config')
    token = get_conf('token','web_token')
    access_token = get_access_token()
    print('==============',access_token)
    get_popup_token(mch_no,token,access_token['data'].get('accessToken'))