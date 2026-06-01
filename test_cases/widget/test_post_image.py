import allure
import pytest

from api.widget.zkme_kyc import post_image



class TestPostImage():
    @allure.title('传入真实的人脸照片，获取人脸向量')
    @pytest.mark.parametrize('live_picture_name',['live_picture.jpeg'])
    def test_post_image_true_live_picture(self,live_picture_name):
        #请求接口
        r = post_image(live_picture_name)
        assert r['code']== 80000000
        assert r['data']['id']
        assert r['data']['data']


    @allure.title('传入非真实的人脸照片，获取人脸向量')
    @pytest.mark.parametrize('live_picture_name', ['live_picture_fault.png'])
    def test_post_image_false_live_picture(self, live_picture_name):
        # 请求接口
        r = post_image(live_picture_name)
        # write_json(r, 'test10')
        assert r['code'] == 80000000
        assert r['data']['id']
        assert r['data']['data']
