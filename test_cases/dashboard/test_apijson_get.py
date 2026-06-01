import allure
import pytest

from api.dashboard.apijson_get import apijson_get
from common.handle_ini import get_conf

class TestDashboardApiJsonGet:
	plan_id=""

	@allure.title('token_apijson_get,获取planid,正常场景')
	def test_apijson_get_correct(self):
		payload={
			"value": 10,
			"planId()": "generateSeq(value)",
			"activity_id": "12",
			"activityId()": "generateSeq(activity_id)",
			"config_id": "13",
			"configId()": "generateSeq(config_id)"
			}
		resp = apijson_get(payload=payload, version='adv')

		assert resp.get('code') == 200
		self.plan_id = resp.get('planId')

	@allure.title('token_apijson_get,,获取planid,异常场景')
	def test_apijson_get_error(self):
		payload = {
			"value": 10,
			"planId()": "generateSeq(value)",
			"activity_id": "122",
			"activityId()": "generateSeq(activity_id)",
			"config_id": "13",
			"configId()": "generateSeq(config_id)"
		}
		resp = apijson_get(payload=payload, version='adv')
		assert resp.get('code') != 200

	@allure.title('token_apijson_get,查询distribution plan列表接口，正常场景')
	def test_apijson_get_list(self):
		plan_id = self.plan_id
		email = get_conf('mch_info', 'email', 'blockchain_config')

		payload_api3 = {
			"[]": {
				"count": 10,
				"query": 2,
				"TdTokenDistributionPlan": {
					"email": email,
					"plan_id": plan_id,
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
		resp = apijson_get(payload_api3, version='adv')
		assert resp.get('code') == 200, "查询distribution plan列表接口失败"
