import allure
import pytest

from api.widget.match import face_certificate_match


class TestMatch():
    @allure.title('人脸和证件匹配校验')
    @pytest.mark.parametrize('IDCard_small_picture,face_picture',[('ID_card_big_head.png','live_picture.jpeg')])
    def test_face_and_certificate_matching(self,IDCard_small_picture,face_picture):
        #请求接口
        r = face_certificate_match(IDCard_small_picture,face_picture)
        assert r['code']== 0 and r['results'][0]['similarity']>0.7

    # @allure.title('人脸和证件不匹配校验')
    # @pytest.mark.parametrize('IDCard_small_picture,face_picture',[('ID_card_big_head1.png','live_picture_fault.png')])
    # def test_face_and_certificate_mismatching(self, IDCard_small_picture,face_picture):
    #     # 请求接口
    #     r = face_certificate_match(IDCard_small_picture,face_picture)
    #     assert r['code'] != 0
    # #     assert len(r['data']['id']) > 0
