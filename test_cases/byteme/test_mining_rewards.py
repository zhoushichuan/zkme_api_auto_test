import time

import allure
import pytest

from api.byteme.details_for_view import polling_report_status
from api.byteme.earn import mining_rewards, query_user_points
from api.byteme.explore import received_customer_input
from api.byteme.report import unlock_report, report_details
from common.handle_yaml import get_yaml_data
from common.running_job import delete_tgid_data


class TestMiningRewards():
    @allure.title('生成面部报告后，可挖矿')
    @pytest.mark.parametrize('tgid',[7773162453])
    def test_success_mining_rewards(self,tgid):
        # 初始化tgid
        r = delete_tgid_data(tgid)
        print('tgid:', tgid)
        if r == True:
            # 1.接收用户信息
            head_img = get_yaml_data('head_img', 'head_img1')
            # 延时3s
            time.sleep(3)
            res = received_customer_input(tgid, head_img)
            if res['code'] == 80301003:
                head_img = get_yaml_data('head_img', 'head_img2')
                res = received_customer_input(tgid, head_img)
            else:
                pass
            reportOrderId = res['data'].get('reportOrderId')
            # 2.查询结果
            status = polling_report_status(tgid, reportOrderId)
            # 断言
            if status=='COMPLETE':
                #3.挖矿
                r = mining_rewards(tgid)
                assert r['code'] == 80000000 and r['msg']=='success'
                #4.查询用户挖矿后的积分
                r = query_user_points(tgid)
                assert r['data'].get('points')==20000
                assert r['code']==80000000
            else:
                pass


    # @allure.title('未生成面部报告，不可挖矿')
    # @pytest.mark.parametrize('tgid',[7773162453])
    # def test_failed_mining_rewards(self,tgid):
    #     # 初始化tgid
    #     r = delete_tgid_data(tgid)
    #     print('tgid:', tgid)
    #     if r == True:
    #         # 3.挖矿
    #         r = mining_rewards(tgid)
    #         assert r['code'] == 80000000 and r['msg']=='success'









