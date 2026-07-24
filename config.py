'''根据MVP原则，此功能暂时用不到，暂时只手动提供字典config_msg而不从配置文件中读取'''

'''
config.py
负责读取并处理配置文件 config.txt 并审查数据合法性，创建一个字典 projoct_config

此文件会自动处理文件，你可以通过访问字典 config_file_reader.projoct_config 来获
取配置信息
如若配置文件配置数据不合法（如'占用端口'不是一个整形），返回自定义错误
'''

'''
1234567890123456789012345678901234567890123456789012345678901234567890123456789012345678901234567890
                             ^30                           ^60               80^
'''

import error


# 临时手动提供而不从文件中读取
config_msg: dir = {
    '数据库地址': './databases/test_database.sqlite',
    '占用端口'  : 56789,
    '连接池大小': 5,
    }
#
config_file = './config.txt'



def file_handle(file_name = config_file, error = error) -> dict[str: str]:
    '''
    读取文件并初步处理成字典

    没有'='或有'###'的行不处理，有'='的行根据'='分割成两部分作为字典的键和值。返回一个包含
    配置信息的字典，字典的键和值均为字符串。

    当一行有且仅有一个'='时，才会被
    '''
    def check_equal_sign(text: str, error = error) -> None:
        '''检查等号数量，数量超过一个则提起错误error.ConfigFileError'''
        if text.count('=') > 1:
            msg = f'\n{text}\n[from config_file_reader.file_handle]配置文件错误，一行配置信息中只能出现一个等号'
            raise error.ConfigFileError(msg)

    def get_data(text: str, error=error) -> tuple(str, str):
        '''从单行无换行符的配置信息中获取信息，返回一个长度为2的元组，元组的第0位作为配置字典的
        一个键，第1位是作为配置字典此键的值，均为str
        此行至少有一个'='，即传入的字符串要经过check_equal_sign()的检验'''
        key, value = text.split('=')
        return (key.strip(), value.strip())

    with open(file_name, encoding='utf-8', mode='r') as file:
        loop = True

        while loop:
            line = file.readline()    # 逐行读取

            if not line:    # line == ' '，读取结束，结束循环
                loop = False
            
            else:
                line = line[:-1]    # 去除行尾的'\n'
