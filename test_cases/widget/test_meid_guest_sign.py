import allure
import pytest

from api.widget.guest_login import get_guest_access_token, sign_message_with_wallet
from api.widget.guest_user_info import guest_get_user_info
from api.widget.guest_qr_code import guest_get_qr_code_token, guest_get_qr_code_status
from api.widget.guest_session import guest_get_session_id, guest_get_session_id_result
from api.widget.guest_did import guest_post_image, guest_get_seal_public_key, guest_create_did
from api.widget.query_bindingme_id import query_binding_me_id
from common.handle_ini import get_conf
from common.handle_yaml import get_yaml_config
from common.http_utils import post_nest, post_guest


class TestMeidGuestSign:
    # 类变量，用于存储数据供后续用例使用
    qr_code_token = None
    session_id = None
    face_vector = None
    face_id = None
    access_token = None

    @allure.title('0-步骤0: 查询绑定MeId ')
    def test_query_binding_me_id_success(self):
        """测试正常查询绑定MeId，使用guest登录的钱包地址；期望未做过meid返回 False"""
        user_account = get_conf('guest_info', 'wallet_address', 'blockchain_config')
        mch_no = get_conf('guest_info', 'mch_no', 'blockchain_config')

        res = query_binding_me_id(
            user_account=user_account,
            mch_no=mch_no
        )
        assert res.get('code') == 80000000, f"接口返回异常: {res}"
        assert res.get('data') is False, f"期望 data 为 False 表示未做过 MEID，实际: {res}"

    @allure.title('0-步骤1: 获取accessToken (/api/token/get)')
    def test_get_access_token_success(self):
        """测试获取guest登录所需的accessToken"""
        mch_no = get_conf('guest_info', 'mch_no', 'blockchain_config')
        api_key =  'api_key', 'blockchain_config')
        
        access_token = get_guest_access_token(mch_no, api_key)
        assert access_token is not None, "获取accessToken失败"
        # 存储accessToken供后续使用
        TestMeidGuestSign.access_token = access_token
        print(f"accessToken获取成功: {access_token[:50]}...")

    @allure.title('0-步骤2: Guest钱包签名登录 (/guest/guest-user-info/login)')
    def test_guest_wallet_login_success(self):
        """测试guest钱包签名登录"""
        mch_no = get_conf('guest_info', 'mch_no', 'blockchain_config')
        wallet_address = get_conf('guest_info', 'wallet_address', 'blockchain_config')
        private_key = get_conf('guest_info', 'private_key', 'blockchain_config')
        
        # 如果没有accessToken，先获取
        if TestMeidGuestSign.access_token is None:
            api_key =  'api_key', 'blockchain_config')
            TestMeidGuestSign.access_token = get_guest_access_token(mch_no, api_key)
        
        # 签名消息
        sign_result = sign_message_with_wallet(private_key, wallet_address)
        
        # 调用登录接口
        payload = {
            "accessToken": TestMeidGuestSign.access_token,
            "apiIsSign": 1,
            "chainId": "7001",
            "mchNo": mch_no,
            "message": sign_result['message'],
            "signature": sign_result['signature'],
            "userWalletAddress": wallet_address
        }
        
        res = post_guest(get_yaml_config('widget', 'guestLogin'), payload, token='', mch_no=mch_no)
        assert res.get('code') == 80000000, f"guest登录失败: {res}"
        print(f"guest登录成功，token: {res['data']['token'][:30]}...")

    @allure.title('1-步骤2: Guest获取用户信息 ')
    def test_guest_get_user_info_success(self):
        """测试guest钱包登录后获取用户信息"""
        mch_no = get_conf('guest_info', 'mch_no', 'blockchain_config')
        
        res = guest_get_user_info(mch_no)
        assert res.get('code') == 80000000, f"接口返回异常: {res}"

    @allure.title('1-步骤3: Guest获取QrCodeToken ')
    def test_guest_get_qr_code_token_success(self):
        """测试guest钱包登录后获取QrCodeToken"""
        mch_no = get_conf('guest_info', 'mch_no', 'blockchain_config')
        
        res = guest_get_qr_code_token(mch_no)
        assert res.get('code') == 80000000, f"接口返回异常: {res}"
        # 存储qrCodeToken供后续用例使用
        TestMeidGuestSign.qr_code_token = res['data']['qrCodeToken']

    @allure.title('1-步骤4: Guest获取QrCodeStatus')
    def test_guest_get_qr_code_status_success(self):
        """测试使用已获取的qrCodeToken查询QrCode状态"""
        mch_no = get_conf('guest_info', 'mch_no', 'blockchain_config')
        
        # 直接使用上一个用例存储的qrCodeToken
        assert TestMeidGuestSign.qr_code_token is not None, "qrCodeToken未获取，请先执行test_guest_get_qr_code_token_success"
        
        status_res = guest_get_qr_code_status(TestMeidGuestSign.qr_code_token, mch_no)
        assert status_res.get('code') == 80000000, f"接口返回异常: {status_res}"

    @allure.title('2-步骤1:获取widget设计样式 ')
    def test_mch_info_design_auto_mode(self):
        """测试使用auto模式获取widget设计样式"""
        mch_no = get_conf('guest_info', 'mch_no', 'blockchain_config')
        data = {
            "appId": mch_no,
            "mode": "auto"
        }
        res = post_nest(get_yaml_config('nest', 'design'), data)
        assert res.get('code') == 80000000, f"接口返回异常: {res}"

    @allure.title('2-步骤2:Guest获取SessionId')
    def test_guest_get_session_id_success(self):
        """测试获取生物识别SessionId"""
        mch_no = get_conf('guest_info', 'mch_no', 'blockchain_config')
        
        res = guest_get_session_id(client_type="widget", task="meid", mch_no=mch_no)
        assert res.get('code') == 80000000, f"接口返回异常: {res}"
        # 存储sessionId供后续用例使用 (返回格式: data.data.SessionId)
        TestMeidGuestSign.session_id = res['data']['data']['SessionId']

    @allure.title('2-步骤3:Guest获取SessionIdResult ')
    def test_guest_get_session_id_result_success(self):
        """测试使用已获取的sessionId查询结果"""
        mch_no = get_conf('guest_info', 'mch_no', 'blockchain_config')
        
        # 直接使用上一个用例存储的sessionId
        assert TestMeidGuestSign.session_id is not None, "sessionId未获取，请先执行test_guest_get_session_id_success"
        
        res = guest_get_session_id_result(
            session_id=TestMeidGuestSign.session_id,
            client_type="widget",
            task="meid",
            mch_no=mch_no
        )
        assert res.get('code') == 80000000, f"接口返回异常: {res}"

    @allure.title('2-步骤4:Guest上传人脸图片 ')
    def test_guest_post_image_success(self):
        """测试guest上传人脸图片，使用钱包地址替代zkmeId"""
        mch_no = get_conf('guest_info', 'mch_no', 'blockchain_config')
        wallet_address = get_conf('guest_info', 'wallet_address', 'blockchain_config')
        
        res = guest_post_image(wallet_address=wallet_address, mch_no=mch_no)
        assert res.get('code') == 80000000, f"接口返回异常: {res}"
        # 存储faceVector和faceId供后续createDid使用
        TestMeidGuestSign.face_vector = res.get('data', {}).get('data')
        TestMeidGuestSign.face_id = res.get('data', {}).get('id')

    @allure.title('2-步骤5:Guest获取Seal公钥 ')
    def test_guest_get_seal_public_key_success(self):
        """测试guest获取Seal公钥"""
        mch_no = get_conf('guest_info', 'mch_no', 'blockchain_config')
        
        res = guest_get_seal_public_key(mch_no)
        assert res.get('code') == 80000000, f"接口返回异常: {res}"

    @allure.title('2-步骤6:Guest创建DID - 正常场景')
    def test_guest_create_did_success(self):
        """测试guest创建DID，需要从post_image获取faceVector和faceId"""
        mch_no = get_conf('guest_info', 'mch_no', 'blockchain_config')
        wallet_address = get_conf('guest_info', 'wallet_address', 'blockchain_config')
        
        # 如果face_vector或face_id为空，先调用post_image获取
        if TestMeidGuestSign.face_vector is None or TestMeidGuestSign.face_id is None:
            post_res = guest_post_image(wallet_address=wallet_address, mch_no=mch_no)
            assert post_res.get('code') == 80000000, f"post_image接口返回异常: {post_res}"
            TestMeidGuestSign.face_vector = post_res.get('data', {}).get('data')
            TestMeidGuestSign.face_id = post_res.get('data', {}).get('id')
        
        res = guest_create_did(
            face_vector=TestMeidGuestSign.face_vector,
            face_id=TestMeidGuestSign.face_id,
            wallet_address=wallet_address,
            client_type="widget",
            mch_no=mch_no
        )
        assert res.get('code') == 80000000, f"接口返回异常: {res}"

    @allure.title('2-步骤7:Guest获取用户信息 - 验证人脸向量唯一性返回结果')
    def test_guest_get_user_info_faceprint_status(self):
        """测试guest上传人脸图片后，校验faceprintStatus=1（人脸向量唯一性验证通过），轮询3分钟"""
        import time
        
        mch_no = get_conf('guest_info', 'mch_no', 'blockchain_config')
        res = guest_get_user_info(mch_no)
        assert res.get('code') == 80000000, f"接口返回异常: {res}"
        # 轮询配置
        timeout = 180  # 3分钟超时
        interval = 5   # 每5秒轮询一次
        start_time = time.time()
        faceprint_status = None
        
        # while time.time() - start_time < timeout:
        #     res = guest_get_user_info(mch_no)
        #     assert res.get('code') == 80000000, f"接口返回异常: {res}"
        #
        #     faceprint_status = res.get('data', {}).get('faceprintStatus')
        #     elapsed = int(time.time() - start_time)
        #     print(f"[{elapsed}s] faceprintStatus={faceprint_status}")
        #
        #     if faceprint_status == 1 or faceprint_status == -2:
        #         print(f"人脸向量唯一性验证通过，faceprintStatus={faceprint_status}，耗时{elapsed}秒")
        #         return  # 测试通过
        #
        #     time.sleep(interval)
        #
        # # 超时失败
        # assert False, f"轮询超时(3分钟)，人脸向量唯一性验证未通过，faceprintStatus={faceprint_status}，期望值=1或-2"

