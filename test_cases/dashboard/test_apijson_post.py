import allure
import pytest
from common.handle_ini import get_conf
from api.dashboard.apijson_post import apijson_post
from api.dashboard.apijson_get import apijson_get
from common.handle_ini import get_conf, set_conf
class TestDashboardApiJsonPost:

	@allure.title('token_apijson_post,创建plan，正常场景')
	def test_apijson_post_plan(self):
		payload_api1 = {
			"value": 10,
			"planId()": "generateSeq(value)",
			"activity_id": "12",
			"activityId()": "generateSeq(activity_id)",
			"config_id": "13",
			"configId()": "generateSeq(config_id)"
		}
		resp = apijson_get(payload_api1)


		# 保存生成的 plan_id 用于后续步骤
		plan_id = resp.get('planId')

		activity_id = resp.get('activityId')
		config_id = resp.get('configId')
		mch_no = get_conf('mch_info', 'mch_no', 'blockchain_config')
		email = get_conf('mch_info', 'email', 'blockchain_config')
		token_contract_address = get_conf('plan_info', 'token_contract_address', 'blockchain_config')
		token_network = get_conf('plan_info', 'token_network', 'blockchain_config')
		token_symbol = get_conf('plan_info', 'token_symbol', 'blockchain_config')
		payload={
			"TdTokenDistributionPlan": {
				"plan_id": plan_id,
				"distribution_name": "autotest",
				"token_network": token_network,
				"token_contract_address": token_contract_address,
				"token_symbol": token_symbol,  # 待确认
				"distribution_type": "Airdrop",
				"amount": 0,
				"mch_no": mch_no,
				"blockchain_id": "0x2019",
				"email": email,
				"status": "Draft"
			},
			"TdTokenDistributionPlanExt": {
				"plan_id": plan_id,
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
				"activity_id": activity_id,
				"plan_id": plan_id,
				"claimed_amount": 0,
				"total_amount": 0,
				"claimed_addresses": 0,
				"total_recipients": 0
			},
			"TdClaimPageUiConfig": {
				"config_id": config_id,
				"plan_id": plan_id,
				"dark_color": "",
				"light_color": ""
			}}
		resp = apijson_post(payload=payload, version='adv')
		assert resp.get('code') == 200




