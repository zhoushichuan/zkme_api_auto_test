from common.handle_ini import get_conf
from common.handle_yaml import get_yaml_config
from common.http_utils import post_guest


def guest_get_session_id(client_type: str = "widget", task: str = "meid", mch_no: str = None):
    """
    获取SessionId
    :param client_type: 客户端类型，默认widget
    :param task: 任务类型，默认meid
    :param mch_no: 商户号
    """
    if mch_no is None:
        mch_no = get_conf('guest_info', 'mch_no', 'blockchain_config')
    payload = {
        "clientType": client_type,
        "task": task
    }
    res = post_guest(get_yaml_config('widget', 'guestGetSessionId'), payload, mch_no=mch_no)
    return res


def guest_get_session_id_result(session_id: str, client_type: str = "widget", task: str = "meid", mch_no: str = None):
    """
    获取SessionId结果
    :param session_id: 从getSessionId接口获取的sessionId
    :param client_type: 客户端类型，默认widget
    :param task: 任务类型，默认meid
    :param mch_no: 商户号
    """
    if mch_no is None:
        mch_no = get_conf('guest_info', 'mch_no', 'blockchain_config')
    payload = {
        "sessionId": session_id,
        "clientType": client_type,
        "task": task
    }
    res = post_guest(get_yaml_config('widget', 'guestGetSessionIdResult'), payload, mch_no=mch_no)
    return res

