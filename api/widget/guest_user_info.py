from common.handle_ini import get_conf
from common.handle_yaml import get_yaml_config
from common.http_utils import post_guest


def guest_get_user_info(mch_no: str = None):
    """
    获取guest用户信息
    """
    if mch_no is None:
        mch_no = get_conf('guest_info', 'mch_no', 'blockchain_config')
    res = post_guest(get_yaml_config('widget', 'guestGetUserInfo'), None, mch_no=mch_no)
    return res

