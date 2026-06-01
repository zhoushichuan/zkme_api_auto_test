from common.handle_yaml import get_yaml_config
from common.http_utils import post_wg


def get_country_credential_list(country):
    '''getCountryCredentialList接口封装'''
    #请求数据
    data = {"countryCode":country}
    #请求接口
    res = post_wg(get_yaml_config('widget','getCountryCredentialList'),data)
    print(res)
    return res


if __name__=='__main__':
    get_country_credential_list('CHN')
