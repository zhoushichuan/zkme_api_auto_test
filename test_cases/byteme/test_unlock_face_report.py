import time

import allure
import pytest

from api.byteme.details_for_view import polling_report_status
from api.byteme.explore import received_customer_input
from api.byteme.report import unlock_report, report_details
from common.handle_yaml import get_yaml_data
from common.running_job import delete_tgid_data


class TestUnlockFaceReport():
    @allure.title('解锁面部报告')
    @pytest.mark.parametrize('tgid',[7773162453])
    def test_unlock_face_report(self,tgid):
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
                # 3.解锁报告
                r = unlock_report(reportOrderId)
            assert r['code'] == 80000000 and r['msg']=='success'










