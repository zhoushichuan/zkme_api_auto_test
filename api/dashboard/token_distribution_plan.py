from typing import Optional, Dict, Any
from common.handle_yaml import get_yaml_config
from common.http_utils import post_ds


def create_distribution_plan(kyc_program_id: int, plan_name: str = "Test Plan", 
                           token_symbol: str = "TEST", total_amount: str = "10000",
                           version: str = 'adv') -> Dict[str, Any]:
    """
    创建 Token Distribution Plan (步骤1-16)
    """
    payload = {
        "value": 10,
        "planId()": "generateSeq(value)",
        "TdTokenDistributionPlan": {
            "kyc_program_id": kyc_program_id,
            "plan_name": plan_name,
            "token_symbol": token_symbol,
            "total_amount": total_amount,
            "status": 1
        }
    }
    return post_ds(get_yaml_config('dashboard', 'apijson_post'), payload, version)


def update_plan_step(plan_ext_id: str, plan_id: str, kyc_program_id: int, 
                    step: int = 6, version: str = 'adv') -> Dict[str, Any]:
    """
    更新 Distribution Plan 状态 (步骤17)
    """
    payload = {
        "TdTokenDistributionPlanExt": {
            "id": plan_ext_id,
            "plan_id": plan_id,
            "step": step,
            "kyc_program_id": kyc_program_id
        }
    }
    return post_ds(get_yaml_config('dashboard', 'apijson_put'), payload, version)


def query_recipients(plan_id: str, page: int = 0, count: int = 100, 
                    version: str = 'adv') -> Dict[str, Any]:
    """
    查询接收者列表 (步骤18)
    """
    payload = {
        "[]": {
            "page": page,
            "count": count,
            "query": 2,
            "TdRecipient": {
                "plan_id": plan_id,
                "@order": "created_at-"
            }
        }
    }
    return post_ds(get_yaml_config('dashboard', 'apijson_get'), payload, version)


def create_blockchain_project(plan_id: str, force: bool = True, 
                            version: str = 'adv') -> Dict[str, Any]:
    """
    创建区块链项目 (步骤19)
    """
    payload = {
        "createProjectTxId()": "createProject(plan_id,force)",
        "force": force,
        "plan_id": plan_id
    }
    return post_ds(get_yaml_config('dashboard', 'apijson_get'), payload, version)


def add_recipients(plan_id: str, recipients: list, version: str = 'adv') -> Dict[str, Any]:
    """
    批量添加接收者到 Distribution Plan
    """
    payload = {
        "[]": {
            "TdRecipient": []
        }
    }
    
    for i, recipient in enumerate(recipients):
        recipient_data = {
            "plan_id": plan_id,
            "wallet_address": recipient.get("wallet_address"),
            "amount": recipient.get("amount", "2100.000000000000000000"),
            "batch_order": i
        }
        payload["[]"]["TdRecipient"].append(recipient_data)
    
    return post_ds(get_yaml_config('dashboard', 'apijson_post'), payload, version) 