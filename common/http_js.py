import json
import os
#coding:utf-8
import json
class Json_operate:

    def jsonWrite(self, json_data, json_file):
        '''.json文件创建'''
        json_file.write(json.dumps(json_data, indent=4, ensure_ascii=False))
        json_file.close()
        return True


    def jsonRead(self,json_file):
        with open(json_file, "r", encoding='utf-8') as f:

            row_data = json.load(f)
            return row_data

    def jsonGead(self,json_file, id):
        self.data = self.jsonRead(json_file)
        return self.data[id]



