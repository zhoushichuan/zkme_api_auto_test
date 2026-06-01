import pytest
import allure
import os

from common.auto_test_report import send_autotest_report

#执行测试，生成测试报告
# pytest.main(['--json-report', f'--json-report-file=test_reports/pytest_result/report.json'])
pytest.main(['-s','-v','./test_cases','--alluredir','test_reports/results','--clean-alluredir','--json-report', f'--json-report-file=test_reports/pytest_result/report.json'])
os.system("allure generate  ./test_reports/results -o ./test_reports/reports --clean ")
#发送机器人消息
send_autotest_report()