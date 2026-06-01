
import allure
import pytest

from api.widget.ID_scan_process import ID_scan_process
from api.widget.get_mch_config import get_mch_config
from api.widget.zkme_kyc import auto_complete_kyc_flow
from common.get_value_by_key import parse_field
from common.handle_ini import get_conf


class TestKYCFlow():
    @allure.title('完成kyc流程')
    @pytest.mark.parametrize('id_card,live_picture',[('ID_card.jpg','live_picture.jpeg')])
    def test_complete_kyc_flow(self,id_card,live_picture):
       r = auto_complete_kyc_flow(id_card,live_picture)
       assert r.get('code')==80000000 and r.get('msg') =='success'