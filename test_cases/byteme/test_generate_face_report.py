import time

import allure
import pytest

from api.byteme.details_for_view import polling_report_status
from api.byteme.explore import received_customer_input
from api.byteme.report import report_details, show_user_report
from common.handle_yaml import get_yaml_data
from common.random_email import generate_random_string
from common.running_job import delete_tgid_data


class TestGenerateFaceReport():
    @allure.title('用户正常生成面部报告')
    @pytest.mark.parametrize('tgid',[7773162453])
    def test_generate_face_report(self,tgid):
    # try:
        #初始化tgid
        r = delete_tgid_data(tgid)
        print('tgid:',tgid)
        if r==True:
            #1.接收用户信息
            head_img = get_yaml_data('head_img','head_img1')
            #延时3s
            time.sleep(3)
            res = received_customer_input(tgid,head_img)
            if res['code']==80301003:
                head_img = get_yaml_data('head_img', 'head_img2')
                res = received_customer_input(tgid, head_img)
            else:
                pass
            reportOrderId = res['data'].get('reportOrderId')
            #2.查询结果
            status = polling_report_status(tgid,reportOrderId)
            # 断言
            assert status == 'COMPLETE'
            #3.查询报告详情
            r = report_details(tgid,reportOrderId)
            assert r['code']==80000000 and r['data'].get('reportStatus')=='COMPLETE'
            assert r['data']['reportContent'] is not None
            assert r['data']['reportContent']['newHeadImg'] is not None
        else:
            assert r
        # except Exception as e:
        #     print(e)

    @allure.title('同一个tgid可生成3份面部分析报告')
    @pytest.mark.parametrize('tgid', [7773162453])
    def test_generate_3_face_reports(self,tgid):
        #1.接收用户上传的第一张照片信息
        head_img = get_yaml_data('head_img','head_img2')
        head_img1 = head_img + generate_random_string(3)
        res = received_customer_input(tgid,head_img1)
        reportOrderId = res['data'].get('reportOrderId')
        #2.查询第一份报告结果
        status = polling_report_status(tgid,reportOrderId)
        assert status=='COMPLETE'
        #3.接收用户上传的第二份报告信息
        head_img2 = head_img + generate_random_string(3)
        res = received_customer_input(tgid, head_img2)
        reportOrderId = res['data'].get('reportOrderId')
        # 4.查询第二份报告结果
        status = polling_report_status(tgid, reportOrderId)
        assert status == 'COMPLETE'
        #4.查询用于报告总数
        r = show_user_report(tgid)
        assert len(r['data']['reportList'])==3





