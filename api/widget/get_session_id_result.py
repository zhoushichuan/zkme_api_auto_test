from api.widget.get_session_id import get_session_id
from common.handle_ini import get_conf, set_conf
from common.handle_yaml import get_yaml_config
from common.http_utils import post_web, post_wg


def get_session_id_result(sessionId):
    '''登录活体服务接口封装'''
    #请求数据
    data = {
        "clientType": "widget",
        "task": "kyc",
        'sessionId':sessionId
    }
    #请求接口
    res = post_wg(get_yaml_config('widget','getSessionIdResult'),data)
    print('res=>>',res)
    return res

if __name__=='__main__':
    res = get_session_id()
    get_session_id = res['data']['data']['SessionId']
    get_session_id_result(get_session_id)