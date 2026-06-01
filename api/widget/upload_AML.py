import json

from api.widget.ID_scan_process import ID_scan_process
from common.a34_face_embed_mvp.lib.MsgAesCryptor import MsgAesCryptor

# from common.a34_face_embed_mvp.lib.MsgAesCryptor import MsgAesCryptor
from common.get_value_by_key import get_json_value_by_key
from common.handle_ini import get_conf, set_conf
from common.handle_yaml import get_yaml_config, get_yaml_data
from common.http_utils import post_web, post_wg


def upload_aml(encryptText):
    '''upload_aml接口封装'''
    #生成encryptText
    # credentials_data = ID_scan_process('ID_card.jpg')
    # identityName = get_json_value_by_key(credentials_data,'DocumentName')
    # print('========identityName=======',identityName)
    # credentials_obj = {"identityName":'China - Id Card (2004)',
    #                    "identityNo":'360724199208074036',
    #                    "fullName":'周世传',
    #                    "zkmeId":get_conf('user_info','zkmeid')
    #                    }
    # #对credentials_obj对象进行aes cbc加密
    # encryptText = MsgAesCryptor.encrypt_text(json.dumps(credentials_obj))
    print('=====encryptText=========',encryptText)
    #请求数据
    data = {
        "encryptText":encryptText
    } 
    #请求接口
    res = post_wg(get_yaml_config('widget','uploadAml'),data)
    print('res=>>',res)
    return res

if __name__=='__main__':
    upload_aml(get_yaml_data('ID_info','ZHOU_ID_INFO','AML_encryptText'))