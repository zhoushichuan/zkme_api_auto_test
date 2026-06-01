from common.handle_ini import get_conf
from common.handle_yaml import get_yaml_config
from common.http_utils import post_guest


def guest_get_qr_code_token(mch_no: str = None):
    """
    获取QrCode Token
    """
    if mch_no is None:
        mch_no = get_conf('guest_info', 'mch_no', 'blockchain_config')
    res = post_guest(get_yaml_config('widget', 'guestGetQrCodeToken'), {}, mch_no=mch_no)
    return res


def guest_get_qr_code_status(qr_code_token: str, mch_no: str = None):
    """
    获取QrCode状态
    :param qr_code_token: 从getQrCodeToken接口获取的qrCodeToken
    :param mch_no: 商户号
    """
    if mch_no is None:
        mch_no = get_conf('guest_info', 'mch_no', 'blockchain_config')
    payload = {
        "qrCodeToken": qr_code_token
    }
    res = post_guest(get_yaml_config('widget', 'guestGetQrCodeStatus'), payload, mch_no=mch_no)
    return res

