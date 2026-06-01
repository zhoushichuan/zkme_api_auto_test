import allure
import pytest

from api.widget.ID_scan_process import ID_scan_process
from api.widget.get_mch_config import get_mch_config
from common.get_value_by_key import parse_field


class TestProcess():
    @allure.title('身份证扫描')
    @pytest.mark.parametrize('photo_name',['ID_card.jpg'])
    def test_process_id_card(self,photo_name):

        #请求接口
        r = ID_scan_process(photo_name)
        id_info = r['id_info']
        #遍历列表中的元组
        flag = 0
        for tu in id_info:
            if tu[0] in [1,5,7,38]:
                tu[1] != ''
                flag+=1
            else:
                pass
        assert flag==4


    # @allure.title('正常的护照扫描')
    # @pytest.mark.parametrize('photo_name',['passport.png'])
    # def test_process_passport(self,photo_name):
    #     # 请求接口
    #     r = ID_scan_process(photo_name)
    #     id_info = r['id_info']
    #     # 遍历列表中的元组
    #     flag = 0
    #     for tu in id_info:
    #         if tu[0] in [1, 5, 7, 38]:
    #             tu[1] != ''
    #             flag += 1
    #         else:
    #             pass
    #     assert flag == 4

    @allure.title('驾驶证扫描')
    @pytest.mark.parametrize('photo_name', ['driving_licence.png'])
    def test_process_driving_licence(self, photo_name):
        # 请求接口
        r = ID_scan_process(photo_name)
        id_info = r['id_info']
        # 遍历列表中的元组
        flag = 0
        for tu in id_info:
            if tu[0] in [1,2,68222981,38]:
                tu[1] != ''
                flag += 1
            else:
                pass
        assert flag == 4