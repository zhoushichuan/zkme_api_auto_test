
from requests import post

from common.handle_ini import get_conf
from common.handle_mysql import HandleMysql
from common.handle_yaml import get_yaml_config
from common.http_utils import post_nest


def get_access_token(api_key=
    '''项目方获取access token'''
    # 请求数据
    mch_no = get_conf('mch_info', 'mch_no', 'blockchain_config')
    if api_key is None:
        sql = f"select api_key from zkme.mch_api_key mak where mch_no='{mch_no}' and state=1;"
        mch_api_key =  'zkme').query_sql(sql)
        api_key = 
    else:
        pass
    data = {"appId":mch_no,"apiKey":api_key,"apiModePermission":0,"lv":1}
    # 请求接口
    res = post_nest(get_yaml_config('nest', 'get_access_token'), data)
    return res

if __name__=='__main__':
    get_access_token()