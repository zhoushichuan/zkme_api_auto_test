import json
from typing import Optional
from common.handle_yaml import get_yaml_config
from common.http_utils import post_ds


def apijson_get( payload, version: str = 'adv'):

	return post_ds(get_yaml_config('dashboard', 'apijson_get'), payload, version) 