from common.block_chain.generate_wallet_address import generate_public_key
from common.handle_ini import get_conf, set_conf
from common.handle_yaml import get_yaml_config
from common.http_utils import post_wg


def generate_ssi_wallet(clientPublicKey,zkmeId):
    '''generateSsiWallet接口封装'''
    #请求数据
    data = {"clientPublicKey":clientPublicKey,"zkmeId":zkmeId}
    #请求接口
    res = post_wg(get_yaml_config('widget','generateSsiWallet'),data)
    print(res)
    if res['code']==80000000:
        set_conf('user_info','ssi_wallet_addr',res['data']['walletAddress'])
    else:
        pass
    return res


if __name__=='__main__':
    pub_key = generate_public_key()
    zkmeId = get_conf('user_info','zkmeid')
    generate_ssi_wallet(pub_key,zkmeId)