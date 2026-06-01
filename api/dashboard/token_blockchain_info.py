"""
Token区块链信息接口
处理与区块链相关的Token信息查询
"""
from common.handle_yaml import get_yaml_config
from common.http_utils import post_ds


def token_blockchain_info(payload: dict, version: str = 'adv'):
    """
    获取Token区块链信息
    
    :param payload: 请求体数据，通常包含chainId
    :param version: 版本类型 ('adv', 'std', 'spl')
    :return: 响应结果
    """
    return post_ds(get_yaml_config('dashboard', 'token_blockchain_info'), payload, version)


def get_blockchain_info_by_chain_id(chain_id: str, version: str = 'adv'):
    """
    根据链ID获取区块链信息
    
    :param chain_id: 区块链ID（如："8217"）
    :param version: 版本类型 ('adv', 'std', 'spl')
    :return: 响应结果
    """
    payload = {
        "chainId": chain_id
    }
    
    return token_blockchain_info(payload, version)
