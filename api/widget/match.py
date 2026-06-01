import base64

from common.handle_picture import image_to_byte
from common.http_utils import post_app, post_phone


def face_certificate_match(IDCard_small_picture,face_picture):
	'''人脸证件扫描'''
	#
	url = 'https://faceapi.zk.me/api/match'
	card_small_picture_base64 = base64.b64encode(image_to_byte(IDCard_small_picture)).decode('utf-8')
	face_picture_base64 = base64.b64encode(image_to_byte(face_picture)).decode('utf-8')
	#请求数据
	data = {
		"images": [{
		"type": 3,
		"data": card_small_picture_base64,
		"index": 0
		}, {
		"type": 2,
		"data":face_picture_base64,
		"index": 1
		}],
		"thumbnails": True
	}
	#请求接口
	r = post_app(url,data)
	print('============face_certificate_match==========================',r)
	return r

if __name__=='__main__':
	IDCard_small_picture = 'ID_card_big_head.png'
	face_picture='live_picture.jpeg'
	face_certificate_match(IDCard_small_picture,face_picture)