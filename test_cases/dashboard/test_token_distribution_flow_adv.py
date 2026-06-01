"""
Token分发方案测试流程 - 优化版本
拆分为独立的测试用例，提高可维护性和稳定性
"""
import allure
import pytest
import json
import os
import sys
from typing import Dict, Any, Optional

# 添加zkme_auto_test目录到路径，使相对导入可以工作
current_dir = os.path.dirname(os.path.abspath(__file__))
zkme_auto_test_dir = os.path.dirname(os.path.dirname(current_dir))
if zkme_auto_test_dir not in sys.path:
    sys.path.insert(0, zkme_auto_test_dir)

from api.dashboard.apijson_get import apijson_get
from api.dashboard.apijson_post import apijson_post
from api.dashboard.apijson_put import apijson_put
from api.dashboard.apijson_delete import apijson_delete, delete_recipient
from api.dashboard.log_in_dashboard import login_ds
from api.dashboard.token_file_recipient import (
    token_complete_workflow, 
    token_file_upload, 
    token_file_download_url,
    get_default_file_path
)
from api.dashboard.token_blockchain_info import token_blockchain_info
from common.handle_ini import get_conf


class TestData:
    """测试数据管理类，用于在测试用例之间共享数据"""
    
    def __init__(self):
        self.data = {}
        
    def set(self, key: str, value: Any) -> None:
        """设置测试数据"""
        self.data[key] = value
        print(f"📝 设置测试数据 {key}: {value}")
        
    def get(self, key: str, default: Any = None) -> Any:
        """获取测试数据"""
        value = self.data.get(key, default)
        print(f"📖 获取测试数据 {key}: {value}")
        return value
        
    def clear(self) -> None:
        """清空测试数据"""
        self.data.clear()
        print("🗑️ 清空测试数据")


# 全局测试数据实例
test_data = TestData()


class TokenDistributionTestBase:
    """Token分发测试基础类，包含公共方法和工具函数"""
    
    @staticmethod
    def login_and_assert(version: str = 'adv') -> None:
        """登录并断言成功"""
        with allure.step("用户登录"):
            login_result = login_ds(kyc_versions=version)
            assert login_result is not None, "登录失败"
            print("✅ 登录成功")
    
    @staticmethod
    def get_time_range() -> tuple:
        """获取时间范围（当前时间+1天到+2天）"""
        from datetime import datetime, timedelta
        
        current_time = datetime.now()
        time_plus_1day = current_time + timedelta(days=1)
        time_plus_2days = current_time + timedelta(days=2)
        
        timestamp_plus_1day = int(time_plus_1day.timestamp())
        timestamp_plus_2days = int(time_plus_2days.timestamp())
        
        print(f"⏰ 时间范围: {timestamp_plus_1day} - {timestamp_plus_2days}")
        return timestamp_plus_1day, timestamp_plus_2days
    
    @staticmethod
    def safe_api_call(func, *args, expected_code: int = 200, error_msg: str = "API调用失败", **kwargs) -> Dict[str, Any]:
        """安全的API调用，包含错误处理"""
        try:
            print(f"🔄 调用API: {func.__name__}")
            print(f"参数: args={args}, kwargs={kwargs}")
            result = func(*args, **kwargs)
            print(f"API响应: {result}")
            actual_code = result.get('code')
            assert actual_code == expected_code, f"{error_msg}: 期望code={expected_code}, 实际code={actual_code}, 响应={result}"
            print(f"✅ API调用成功: {func.__name__}")
            return result
        except Exception as e:
            print(f"❌ {error_msg}: {e}")
            print(f"调用函数: {func.__name__}")
            print(f"传入参数: args={args}, kwargs={kwargs}")
            raise
    
    @staticmethod
    def extract_from_response(response: Dict[str, Any], path: str, description: str = "") -> Any:
        """从响应中安全提取数据"""
        try:
            # 直接使用原始测试的逻辑，避免复杂的路径解析
            if path == "[].[0].TdTokenDistributionPlanExt.id":
                value = response["[]"][0]["TdTokenDistributionPlanExt"]["id"]
            elif path == "[].[0].TdClaimPageUiConfig.id":
                value = response["[]"][0]["TdClaimPageUiConfig"]["id"]
            elif path == "[].[0].recipient_id":
                value = response["[]"][0]["recipient_id"]
            elif path == "[].[0].recipientId":
                value = response["[]"][0]["recipientId"]
            else:
                # 对于其他路径，使用原始的简单访问方式
                # 例如：response.get('key') 或 response['key']['subkey']
                print(f"⚠️ 未预定义的路径: {path}")
                print(f"响应结构: {response}")
                # 尝试通用解析（但要正确处理[]数组）
                if path.startswith("[].[0]."):
                    field = path.replace("[].[0].", "")
                    value = response["[]"][0][field]
                else:
                    # 简单的键访问
                    value = response.get(path)
            
            print(f"✅ 提取{description}: {value}")
            return value
        except (KeyError, IndexError, TypeError, ValueError) as e:
            print(f"❌ 提取{description}失败 (路径: {path}): {e}")
            print(f"响应内容结构: {type(response)}")
            if isinstance(response, dict) and "[]" in response:
                print(f"数组内容: {response['[]']}")
                if len(response["[]"]) > 0:
                    print(f"第一个元素: {response['[]'][0]}")
            raise AssertionError(f"无法从响应中提取{description}: {e}")


class TestTokenDistributionFlow(TokenDistributionTestBase):
    """Token分发方案测试流程"""
    
    @allure.title("步骤1: 创建基础分发方案")
    @allure.description("创建Token分发方案的基础信息，包括plan_id、activity_id等")
    def test_01_create_distribution_plan(self):
        """创建基础分发方案"""
        self.login_and_assert()
        
        with allure.step("生成基础ID"):
            payload = {
                "value": 10,
                "planId()": "generateSeq(value)",
                "activity_id": "12", 
                "activityId()": "generateSeq(activity_id)",
                "config_id": "13",
                "configId()": "generateSeq(config_id)"
            }
            response = self.safe_api_call(
                apijson_get, payload, version='adv',
                error_msg="生成基础ID失败"
            )
            
            # 保存生成的ID
            test_data.set('plan_id', response.get('planId'))
            test_data.set('activity_id', response.get('activityId'))
            test_data.set('config_id', response.get('configId'))
        
        with allure.step("创建分发方案详细信息"):
            # 获取配置信息
            mch_no = get_conf('mch_info', 'mch_no', 'blockchain_config')
            email = get_conf('mch_info', 'email', 'blockchain_config')
            token_contract_address = get_conf('plan_info', 'token_contract_address', 'blockchain_config')
            token_network = get_conf('plan_info', 'token_network', 'blockchain_config')
            token_symbol = get_conf('plan_info', 'token_symbol', 'blockchain_config')
            
            payload = {
                "TdTokenDistributionPlan": {
                    "plan_id": test_data.get('plan_id'),
                    "distribution_name": "autotest",
                    "token_network": token_network,
                    "token_contract_address": token_contract_address,
                    "token_symbol": token_symbol,
                    "distribution_type": "Airdrop",
                    "amount": 0,
                    "mch_no": mch_no,
                    "blockchain_id": "0x2019",
                    "email": email,
                    "status": "Draft"
                },
                "TdTokenDistributionPlanExt": {
                    "plan_id": test_data.get('plan_id'),
                    "step": 2,
                    "website": "",
                    "x_account": "",
                    "telegram": "",
                    "discord": "",
                    "kyc_program_id": "",
                    "display_timezone": "UTC+08:00 (Beijing (China), Singapore)",
                    "timezone": "UTC+08:00"
                },
                "TdDistributionActivity": {
                    "activity_id": test_data.get('activity_id'),
                    "plan_id": test_data.get('plan_id'),
                    "claimed_amount": 0,
                    "total_amount": 0,
                    "claimed_addresses": 0,
                    "total_recipients": 0
                },
                "TdClaimPageUiConfig": {
                    "config_id": test_data.get('config_id'),
                    "plan_id": test_data.get('plan_id'),
                    "dark_color": "",
                    "light_color": ""
                }
            }
            
            response = self.safe_api_call(
                apijson_post, payload, version='adv',
                error_msg="创建分发方案失败"
            )
            
            # 保存创建结果的ID
            plan_internal_id = response.get('TdTokenDistributionPlan', {}).get('id')
            test_data.set('plan_internal_id', plan_internal_id)
        
        with allure.step("查询并获取扩展信息"):
            payload = {
                "[]": {
                    "count": 10,
                    "query": 2,
                    "TdTokenDistributionPlan": {
                        "email": email,
                        "plan_id": test_data.get('plan_id'),
                        "status!": "Deleted",
                        "@order": "created_at-"
                    },
                    "TdDistributionActivity": {
                        "plan_id@": "[]/TdTokenDistributionPlan/plan_id"
                    },
                    "TdTokenDistributionPlanExt": {
                        "plan_id@": "[]/TdTokenDistributionPlan/plan_id"
                    },
                    "TdClaimPageUiConfig": {
                        "plan_id@": "[]/TdTokenDistributionPlan/plan_id"
                    }
                },
                "TdMchWhiteList": {}
            }
            
            response = self.safe_api_call(
                apijson_get, payload, version='adv',
                error_msg="查询分发方案列表失败"
            )
            
            # 直接使用原始逻辑提取扩展信息ID
            try:
                plan_ext_id = response["[]"][0]["TdTokenDistributionPlanExt"]["id"]
                ui_config_id = response["[]"][0]["TdClaimPageUiConfig"]["id"]
                print(f"✅ 获取到plan_ext_id: {plan_ext_id}")
                print(f"✅ 获取到ui_config_id: {ui_config_id}")
            except (KeyError, IndexError, TypeError) as e:
                print(f"❌ 获取TdTokenDistributionPlanExt、TdClaimPageUiConfig的id失败: {e}")
                print(f"响应内容: {response}")
                raise AssertionError(f"无法从响应中提取TdTokenDistributionPlanExt、TdClaimPageUiConfig的id: {e}")
            
            test_data.set('plan_ext_id', plan_ext_id)
            test_data.set('ui_config_id', ui_config_id)
    
    @allure.title("步骤2: 上传钱包地址文件")
    @allure.description("上传Excel钱包地址文件并设置时间信息")
    def test_02_upload_recipients_file(self):
        """上传收件人文件"""
        self.login_and_assert()
        
        with allure.step("上传收件人Excel文件"):
            file_path = get_default_file_path()
            workflow_result = token_complete_workflow(
                plan_id=test_data.get('plan_id'),
                file_path=file_path,
                plan_internal_id=test_data.get('plan_internal_id'),
                amount=6,
                version='adv'
            )
            print(f"✅ 文件上传工作流完成: {workflow_result}")
        
        with allure.step("设置分发时间信息"):
            start_date, end_date = self.get_time_range()
            payload = {
                "TdTokenDistributionPlan": {
                    "id": test_data.get('plan_internal_id'),
                    "plan_id": test_data.get('plan_id'),
                    "start_date": start_date,
                    "end_date": end_date
                }
            }
            
            self.safe_api_call(
                apijson_put, payload, version='adv',
                error_msg="设置时间信息失败"
            )
        
        with allure.step("进入步骤3"):
            payload = {
                "TdTokenDistributionPlanExt": {
                    "id": test_data.get('plan_ext_id'),
                    "plan_id": test_data.get('plan_id'),
                    "step": 3
                }
            }
            
            self.safe_api_call(
                apijson_put, payload, version='adv',
                error_msg="进入步骤3失败"
            )
    
    @allure.title("步骤3: 上传Token图片")
    @allure.description("上传Token图片并获取下载URL")
    def test_03_upload_token_image(self):
        """上传Token图片"""
        self.login_and_assert()
        
        with allure.step("上传Token图片文件"):
            image_upload_result = self.safe_api_call(
                token_file_upload, version='adv',
                expected_code=80000000,
                error_msg="Token图片上传失败"
            )
            
            file_path = image_upload_result.get('data', {}).get('filePath')
            assert file_path, "未获取到文件路径"
            test_data.set('image_file_path', file_path)
        
        with allure.step("获取图片下载URL"):
            download_url_result = self.safe_api_call(
                token_file_download_url, test_data.get('image_file_path'),
                expire_hours=8760, version='adv',
                expected_code=80000000,
                error_msg="获取下载URL失败"
            )
            
            download_url = download_url_result.get('data', {}).get('downloadUrl')
            assert download_url, "未获取到下载URL"
            test_data.set('download_url', download_url)
        
        with allure.step("进入步骤4"):
            payload = {
                "TdTokenDistributionPlanExt": {
                    "id": test_data.get('plan_ext_id'),
                    "plan_id": test_data.get('plan_id'),
                    "step": 4,
                    "description": "",
                    "symbol_url": test_data.get('download_url')
                }
            }
            
            self.safe_api_call(
                apijson_put, payload, version='adv',
                error_msg="进入步骤4失败"
            )
    
    @allure.title("步骤4: 设置UI样式")
    @allure.description("设置页面UI颜色样式")
    def test_04_set_ui_style(self):
        """设置UI样式"""
        self.login_and_assert()
        
        with allure.step("设置页面颜色样式"):
            payload = {
                "TdClaimPageUiConfig": {
                    "plan_id": test_data.get('plan_id'),
                    "id": test_data.get('ui_config_id'),
                    "dark_color": "#84B6B8,#005563,#002E33",
                    "light_color": "#005563,#8EDEE3,#E3FFFC"
                }
            }
            
            self.safe_api_call(
                apijson_put, payload, version='adv',
                error_msg="设置UI样式失败"
            )
        
        with allure.step("进入步骤5"):
            payload = {
                "TdTokenDistributionPlanExt": {
                    "id": test_data.get('plan_ext_id'),
                    "plan_id": test_data.get('plan_id'),
                    "step": 5
                }
            }
            
            self.safe_api_call(
                apijson_put, payload, version='adv',
                error_msg="进入步骤5失败"
            )
    
    @allure.title("步骤5: 选择KYC方案")
    @allure.description("选择KYC验证方案并进入步骤6")
    def test_05_select_kyc_program(self):
        """选择KYC方案"""
        self.login_and_assert()
        
        with allure.step("选择KYC方案"):
            program_no = get_conf('plan_info', 'program_no', 'blockchain_config')
            payload = {
                "TdTokenDistributionPlanExt": {
                    "id": test_data.get('plan_ext_id'),
                    "plan_id": test_data.get('plan_id'),
                    "step": 6,
                    "kyc_program_id": program_no
                }
            }
            
            self.safe_api_call(
                apijson_put, payload, version='adv',
                error_msg="选择KYC方案失败"
            )

    @allure.title("步骤6: 部署方案")
    @allure.description("部署方案")
    def test_06_deploy_plan(self):
        """选择KYC方案"""
        self.login_and_assert()

        with allure.step("token/apijson/put"):

            payload = {
                "TdTokenDistributionPlanExt": {
                    "id": test_data.get('plan_ext_id'),
                    "plan_id": test_data.get('plan_id'),
                    "mch_asset_address": "0xbeF45C5eca8E7E1313086A064F5abc0beC5F1e9e"
                }
            }

            self.safe_api_call(
                apijson_put, payload, version='adv',
                error_msg="部署方案失败"
            )
        with allure.step("token/apijson/get"):
            program_no = get_conf('plan_info', 'program_no', 'blockchain_config')
            payload = {
            "createProjectTxId()": "createProject(plan_id,force)",
            "force": False,
            "plan_id": test_data.get('plan_id')
        }

            self.safe_api_call(
                apijson_get, payload, version='adv',
                error_msg="部署方案失败"
            )

    @allure.title("步骤7: 访问c端方案")
    @allure.description("访问c端方案")
    def test_07_toc_claim_home(self):
        """访问c端方案"""
        self.login_and_assert()
        
        with allure.step("1. 获取区块链信息"):
            # 调用区块链信息接口
            blockchain_payload = {
                "chainId": "8217"
            }
            
            blockchain_response = self.safe_api_call(
                token_blockchain_info, blockchain_payload, version='adv',
                expected_code=80000000,
                error_msg="获取区块链信息失败"
            )
            
            print(f"✅ 区块链信息获取成功: {blockchain_response}")
        
        with allure.step("2. 查询plan信息"):
            # 获取测试数据中的plan_id，如果没有则使用默认值
            plan_id = test_data.get('plan_id')
 
            # 调用apijson/get接口查询收件人信息
            recipient_payload = {
                "TdRecipient": {
                    "plan_id": plan_id,
                    "wallet_address": "0xbef45c5eca8e7e1313086a064f5abc0bec5f1e9e"
                }
            }
            
            recipient_response = self.safe_api_call(
                apijson_get, recipient_payload, version='adv',
                expected_code=200,
                error_msg="查询plan信息失败"
            )
            
            print(f"✅ plan信息查询成功: {recipient_response}")
            
            # 保存查询结果到测试数据
            test_data.set('toc_blockchain_info', blockchain_response)
            test_data.set('toc_recipient_info', recipient_response)

class TestWalletOperations(TokenDistributionTestBase):
    """钱包地址操作测试"""
    
    def generate_recipient_id(self) -> tuple:
        """生成recipient_id"""
        with allure.step("生成recipient_id"):
            payload = {
                "[]": {
                    "count": 1,
                    "recipient_id": "11",
                    "recipientId()": "generateSeq(recipient_id)"
                }
            }
            
            response = self.safe_api_call(
                apijson_get, payload, version='adv',
                error_msg="生成recipient_id失败"
            )
            
            # 直接使用原始逻辑提取数据
            recipient_id = response["[]"][0]["recipient_id"]
            recipientId = response["[]"][0]["recipientId"]
            print(f"✅ 获取到recipient_id: {recipient_id}")
            print(f"✅ 获取到recipientId: {recipientId}")


            return recipient_id, recipientId
    
    @allure.title("添加钱包地址")
    @allure.description("为收件人添加钱包地址")
    def test_add_wallet_address(self):
        """添加钱包地址"""
        self.login_and_assert()
        
        # 如果没有plan_id，先生成一个用于测试
        plan_id = test_data.get('plan_id')
        if not plan_id:
            print("⚠️ 没有找到现有的plan_id，生成一个测试用的")
            with allure.step("生成测试用的plan_id"):
                payload = {
                    "value": 10,
                    "planId()": "generateSeq(value)"
                }
                response = self.safe_api_call(
                    apijson_get, payload, version='adv',
                    error_msg="生成测试plan_id失败"
                )
                plan_id = response.get('planId')
                test_data.set('plan_id', plan_id)
                print(f"✅ 生成测试用plan_id: {plan_id}")
        
        with allure.step("生成recipient_id"):
            recipient_id, recipientId = self.generate_recipient_id()
        
        with allure.step("添加钱包地址"):
            payload = {
                "TdRecipient": {
                    "recipient_id": recipientId,
                    "plan_id": plan_id,
                    "wallet_address": "0x5FDD90Daff2957D72E641a79159EaB12c01Fd03C",
                    "amount": "2"
                }
            }
            
            self.safe_api_call(
                apijson_post, payload, version='adv',
                error_msg="添加钱包地址失败"
            )
            
            # 保存用于后续删除
            test_data.set('test_recipient_id', recipientId)
    
    @allure.title("删除钱包地址")
    @allure.description("删除指定的钱包地址")
    def test_delete_wallet_address(self):
        """删除钱包地址"""
        self.login_and_assert()
        
        # 如果没有之前添加的recipient_id，则重新生成一个
        recipient_id = test_data.get('test_recipient_id')
        if not recipient_id:
            with allure.step("先添加一个钱包地址用于删除"):
                # 确保有plan_id
                plan_id = test_data.get('plan_id')
                if not plan_id:
                    print("⚠️ 没有找到现有的plan_id，生成一个测试用的")
                    payload = {
                        "value": 10,
                        "planId()": "generateSeq(value)"
                    }
                    response = self.safe_api_call(
                        apijson_get, payload, version='adv',
                        error_msg="生成测试plan_id失败"
                    )
                    plan_id = response.get('planId')
                    test_data.set('plan_id', plan_id)
                    print(f"✅ 生成测试用plan_id: {plan_id}")
                
                recipient_id, _ = self.generate_recipient_id()
                
                # 添加钱包地址
                add_payload = {
                    "TdRecipient": {
                        "recipient_id": recipient_id,
                        "plan_id": plan_id,
                        "wallet_address": "0x5FDD90Daff2957D72E641a79159EaB12c01Fd03C",
                        "amount": "2"
                    }
                }
                
                self.safe_api_call(
                    apijson_post, add_payload, version='adv',
                    error_msg="添加钱包地址失败"
                )
                
                print(f"✅ 成功添加钱包地址，recipient_id: {recipient_id}")
        
        with allure.step("删除钱包地址"):
            payload = {
                "TdRecipient": {
                    "recipient_id": recipient_id
                }
            }
            
            self.safe_api_call(
                apijson_delete, payload, version='adv',
                error_msg="删除钱包地址失败"
            )
            
            print(f"✅ 成功删除钱包地址，recipient_id: {recipient_id}")


# 注释掉有问题的清理钩子
# @pytest.fixture(scope="session", autouse=True)
# def cleanup_test_data():
#     """测试结束后清理数据"""
#     yield
#     test_data.clear()
#     print("🧹 测试数据已清理")


if __name__ == "__main__":
    # 运行测试示例
    import subprocess
    subprocess.run([
        "python", "-m", "pytest", 
        "test_token_distribution_flow_adv.py",
        "-v", "--allure-results-dir=results"
    ])
