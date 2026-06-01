"""
Normal MEID流程测试用例
使用邮箱登录，商户号: M2023081120589054071383888306057
"""
import allure
import pytest
import time

from api.widget.normal_meid import (
    get_normal_mch_no, get_normal_api_key,
    check_email_normal, send_digits_normal, verify_digits_normal,
    sign_in_with_custom_token, lookup_token,
    get_access_token_normal, popup_login_normal,
    get_user_info_normal, get_mch_config_normal, get_threshold_key_normal,
    get_qr_code_token_normal, get_qr_code_status_normal,
    get_session_id_normal, get_session_id_result_normal,
    post_image_normal, get_seal_public_key_normal, create_did_normal
)
from api.widget.query_bindingme_id import query_binding_me_id
from common.handle_ini import get_conf
from common.handle_yaml import get_yaml_config
from common.http_utils import post_nest
from common.random_email import generate_random_email
from common.handle_redis import read_redis
from common.block_chain.generate_wallet_address import generate_wallets


class TestMeidNormal:
    """Normal MEID流程测试类"""
    
    # 类变量，用于存储数据供后续用例使用
    mch_no = None  # 从配置读取
    api_key =   # 从配置读取
    wallet_address = None
    email = None
    id_token = None
    access_token = None
    wg_token = None
    zkme_id = None
    qr_code_token = None
    session_id = None
    face_vector = None
    face_id = None
    
    @allure.title('0-步骤0: 查询绑定MeId')
    def test_query_binding_me_id_success(self):
        """测试查询绑定MeId，新生成钱包地址，期望未做过meid返回 False"""
        # 从配置读取商户号和api_key
        TestMeidNormal.mch_no = get_normal_mch_no()
        TestMeidNormal.api_key = 
        print(f"商户号: {TestMeidNormal.mch_no}")
        
        # 生成新的钱包地址
        wallet = generate_wallets(1)[0]
        TestMeidNormal.wallet_address = wallet['address']
        print(f"生成钱包地址: {TestMeidNormal.wallet_address}")
        
        res = query_binding_me_id(
            user_account=TestMeidNormal.wallet_address,
            mch_no=TestMeidNormal.mch_no
        )
        assert res.get('code') == 80000000, f"接口返回异常: {res}"
        assert res.get('data') is False, f"期望 data 为 False 表示未做过 MEID，实际: {res}"
    
    @allure.title('0-步骤1: 检查邮箱 (/popup/api/checkEmail)')
    def test_check_email_success(self):
        """测试检查邮箱接口"""
        # 生成随机邮箱
        TestMeidNormal.email = generate_random_email()
        print(f"生成邮箱: {TestMeidNormal.email}")
        
        res = check_email_normal(TestMeidNormal.email)
        assert res.get('code') == 80000000, f"接口返回异常: {res}"
    
    @allure.title('0-步骤2: 发送验证码 (/nest/api/sendDigitsV2)')
    def test_send_digits_success(self):
        """测试发送验证码接口"""
        assert TestMeidNormal.email is not None, "邮箱未生成，请先执行test_check_email_success"
        
        res = send_digits_normal(TestMeidNormal.email)
        assert res.get('code') == 80000000, f"接口返回异常: {res}"
    
    @allure.title('0-步骤3: 验证验证码 (/nest/api/verifyDigits)')
    def test_verify_digits_success(self):
        """测试验证验证码接口"""
        assert TestMeidNormal.email is not None, "邮箱未生成"
        
        # 从Redis读取验证码
        time.sleep(1)
        digit = read_redis(2, 'VERIFY_DIGITS_' + TestMeidNormal.email)
        assert digit is not None, f"无法从Redis获取验证码，邮箱: {TestMeidNormal.email}"
        
        res = verify_digits_normal(TestMeidNormal.email, digit)
        assert res.get('code') == 80000000, f"接口返回异常: {res}"
        
        # 存储customToken
        custom_token = res['data']['customToken']
        
        # 继续调用signInWithCustomToken
        r = sign_in_with_custom_token(custom_token)
        assert 'idToken' in r, f"signInWithCustomToken失败: {r}"
        TestMeidNormal.id_token = r['idToken']
    
    @allure.title('0-步骤4: lookup校验token')
    def test_lookup_token_success(self):
        """测试lookup接口校验token"""
        assert TestMeidNormal.id_token is not None, "idToken未获取"
        
        res = lookup_token(TestMeidNormal.id_token)
        assert 'users' in res, f"lookup失败: {res}"
    
    @allure.title('0-步骤5: 获取accessToken (/api/token/get)')
    def test_get_access_token_success(self):
        """测试获取accessToken"""
        access_token = get_access_token_normal(TestMeidNormal.mch_no, TestMeidNormal.api_key)
        assert access_token is not None, "获取accessToken失败"
        TestMeidNormal.access_token = access_token
        print(f"accessToken获取成功: {access_token[:50]}...")
    
    @allure.title('0-步骤6: popup登录 (/popup/api/login)')
    def test_popup_login_success(self):
        """测试popup登录接口"""
        assert TestMeidNormal.id_token is not None, "idToken未获取"
        assert TestMeidNormal.access_token is not None, "accessToken未获取"
        assert TestMeidNormal.wallet_address is not None, "钱包地址未生成"
        
        res = popup_login_normal(
            id_token=TestMeidNormal.id_token,
            access_token=TestMeidNormal.access_token,
            wallet_address=TestMeidNormal.wallet_address,
            mch_no=TestMeidNormal.mch_no
        )
        assert res.get('code') == 80000000, f"登录失败: {res}"
        TestMeidNormal.wg_token = res['data']['token']
        print(f"登录成功，token: {TestMeidNormal.wg_token[:30]}...")
    
    @allure.title('1-步骤1: 获取用户信息 (/popup/api/getUserInfo)')
    def test_get_user_info_success(self):
        """测试获取用户信息"""
        res = get_user_info_normal()
        assert res.get('code') == 80000000, f"接口返回异常: {res}"
        
        # 存储zkmeId
        TestMeidNormal.zkme_id = res.get('data', {}).get('zkmeId')
        assert TestMeidNormal.zkme_id is not None, f"未获取到zkmeId: {res}"
        print(f"zkmeId: {TestMeidNormal.zkme_id}")
    
    @allure.title('1-步骤2: 获取商户配置 (/popup/api/getMchConfig)')
    def test_get_mch_config_success(self):
        """测试获取商户配置"""
        res = get_mch_config_normal(config_type=1)
        assert res.get('code') == 80000000, f"接口返回异常: {res}"
    
    @allure.title('1-步骤3: 获取门限密钥 (/popup/getThresholdKey)')
    def test_get_threshold_key_success(self):
        """测试获取门限密钥"""
        res = get_threshold_key_normal()
        assert res.get('code') == 80000000, f"接口返回异常: {res}"
    
    @allure.title('1-步骤4: 获取QrCodeToken (/popup/api/getQrCodeToken)')
    def test_get_qr_code_token_success(self):
        """测试获取QrCodeToken"""
        res = get_qr_code_token_normal()
        assert res.get('code') == 80000000, f"接口返回异常: {res}"
        
        # 存储qrCodeToken
        TestMeidNormal.qr_code_token = res['data']['qrCodeToken']
    
    @allure.title('1-步骤5: 获取QrCodeStatus (/popup/api/getQrCodeStatus)')
    def test_get_qr_code_status_success(self):
        """测试获取QrCode状态"""
        assert TestMeidNormal.qr_code_token is not None, "qrCodeToken未获取"
        
        res = get_qr_code_status_normal(TestMeidNormal.qr_code_token)
        assert res.get('code') == 80000000, f"接口返回异常: {res}"
    
    @allure.title('2-步骤1: 获取widget设计样式 (/nest/api/mchInfo/design)')
    def test_mch_info_design_success(self):
        """测试获取widget设计样式"""
        data = {
            "appId": TestMeidNormal.mch_no,
            "mode": "auto"
        }
        res = post_nest(get_yaml_config('nest', 'design'), data)
        assert res.get('code') == 80000000, f"接口返回异常: {res}"
    
    @allure.title('2-步骤2: 获取SessionId (/popup/appUserBioAssay/getSessionId)')
    def test_get_session_id_success(self):
        """测试获取SessionId"""
        res = get_session_id_normal(client_type="widget", task="meid")
        assert res.get('code') == 80000000, f"接口返回异常: {res}"
        
        # 存储sessionId (返回格式: data.data.SessionId)
        TestMeidNormal.session_id = res['data']['data']['SessionId']
        print(f"sessionId: {TestMeidNormal.session_id}")
    
    @allure.title('2-步骤3: 获取SessionIdResult (/popup/appUserBioAssay/getSessionIdResult)')
    def test_get_session_id_result_success(self):
        """测试获取SessionId结果"""
        assert TestMeidNormal.session_id is not None, "sessionId未获取"
        
        res = get_session_id_result_normal(
            session_id=TestMeidNormal.session_id,
            client_type="widget",
            task="meid"
        )
        assert res.get('code') == 80000000, f"接口返回异常: {res}"
    
    @allure.title('2-步骤4: 上传人脸图片 (/popup/appUserDid/post_image)')
    def test_post_image_success(self):
        """测试上传人脸图片，使用zkmeId"""
        assert TestMeidNormal.zkme_id is not None, "zkmeId未获取"
        
        res = post_image_normal(zkme_id=TestMeidNormal.zkme_id)
        assert res.get('code') == 80000000, f"接口返回异常: {res}"
        
        # 存储faceVector和faceId
        TestMeidNormal.face_vector = res.get('data', {}).get('data')
        TestMeidNormal.face_id = res.get('data', {}).get('id')
    
    @allure.title('2-步骤5: 获取Seal公钥 (/popup/appUserDid/getSealPublicKey)')
    def test_get_seal_public_key_success(self):
        """测试获取Seal公钥"""
        res = get_seal_public_key_normal()
        assert res.get('code') == 80000000, f"接口返回异常: {res}"
    
    @allure.title('2-步骤6: 创建DID')
    def test_create_did_success(self):
        """测试创建DID"""
        # 如果face_vector或face_id为空，先调用post_image获取
        if TestMeidNormal.face_vector is None or TestMeidNormal.face_id is None:
            assert TestMeidNormal.zkme_id is not None, "zkmeId未获取"
            post_res = post_image_normal(zkme_id=TestMeidNormal.zkme_id)
            assert post_res.get('code') == 80000000, f"post_image接口返回异常: {post_res}"
            TestMeidNormal.face_vector = post_res.get('data', {}).get('data')
            TestMeidNormal.face_id = post_res.get('data', {}).get('id')
        
        res = create_did_normal(
            face_vector=TestMeidNormal.face_vector,
            face_id=TestMeidNormal.face_id,
            client_type="widget"
        )
        assert res.get('code') == 80000000, f"接口返回异常: {res}"
    
    @allure.title('2-步骤7: 获取用户信息 - 验证接口正常')
    def test_get_user_info_faceprint_status(self):
        """测试上传人脸图片后获取用户信息"""
        res = get_user_info_normal()
        assert res.get('code') == 80000000, f"接口返回异常: {res}"
        
        faceprint_status = res.get('data', {}).get('faceprintStatus')
        print(f"faceprintStatus={faceprint_status}")

