import base64

from requests import post

from common.get_value_by_key import get_json_value_by_key, parse_field
from common.handle_json import write_json
from common.handle_picture import image_to_byte
from common.http_utils import post_app, post_phone, post_wg


def ID_scan_process(image_name):
    '''证件扫描'''
    url = 'https://docreader.zk.me/api/process'
    b64 = base64.b64encode(image_to_byte(image_name))
    #请求参数
    data = {
        "processParam": {
            "scenario": "FullProcess",
            "dateFormat": "yyyy-mm-dd",
            "doublePageSpread": True,
            "imageQa": {
                "moireCheck": True,
                "colornessCheck": True
            }
        },
        "List": [
            {
                "ImageData": {
                "image":'data:image/png;base64,'+b64.decode("utf-8")

                },
                "light": 6,
                "page_idx": 0
            }
        ],
        "systemInfo": {
            "license": "AAEAAKouMk86YPoS6q68ltk9VqfSYkkKJJa3GzNaKFcghmwgzAt4xFrtMY2H7aYlPIfikjqcrbVp98FRPTJ5oqmCRx2a5zKIDDUxps0gmXkaS00EFV13BWqp89axCm2MRuPLBxZxKiTToXka+4LudXB7+h9M0IgF1rFsLxlcnTxZngN65rSHlhXWXWeWuDHbmhEgiWKGV/+y/cXbo1rntGCnjkJoteOwBE1ythIzCkKeIbQvUdKOS5mv5gjGu/EvNZh3a1vtx/22m1GnIHQ9qVi29/pS8N/LmfQXaGsELDRQSUnCCW+Ahh7Yktozwk10kZqXbYsl63k2ewvGVeKNoHTVVLHkAAAAAAAAEC9A5KPLMADsuwcaldKB4tD93NU+GIUkWjMQVuVq/54QepukQiiqxHlKyzZferlrFQeqz3FEa3yihYVcv54+R54XcE8PEz6aqb8rtigkTDG2apu6EntvASnCTPZ73TN9P+n68M9RgmPPZlAeuMGuTXH8gXqynsjVBTSTrzk8d2+rTNF10FDXSKD+SM4Tnwx0CgYcPkMd3aNLIycRpYIfjTzEkDidT1K05WrN2ElwpGWb124Xf8EQSCt9xeL2vfWZjR0yM82xh3rM+ZG/1lQrenZ5H4/m35ZTPpcoFvdQU+//"
        }
    }
    #请求接口
    res = post_app(url,data)
    write_json(res,'ocr_data')
    id_info = parse_field(res,'FieldType','Field_Visual')

    print('============================start==============================')
    print(id_info)
    print('==============================end===============================')
    return {'res':res,'id_info':id_info}

if __name__=='__main__':
    r = ID_scan_process('passport.png')
    write_json(r,'test111')

