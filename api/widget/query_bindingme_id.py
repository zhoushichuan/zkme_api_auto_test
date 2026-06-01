from common.handle_yaml import get_yaml_config
from common.http_utils import post_wg


def query_binding_me_id(user_account: str, mch_no: str, token=None):
    """
    查询绑定的MeId接口
    :param user_account: 用户钱包地址
    :param mch_no: 商户号
    :param token: 可选，授权token
    :return: 接口响应
    """
    payload = {
        "userAccount": user_account,
        "mchNo": mch_no
    }
    return post_wg(get_yaml_config('widget', 'queryBindingMeId'), payload, token)

