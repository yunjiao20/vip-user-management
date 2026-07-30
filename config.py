'''
config.py
负责读取并处理配置文件 config.json 并审查数据合法性，创建一个字典 project_config

此文件会自动处理文件，你可以通过访问字典 config_file_reader.project_config 来获
取配置信息
如若配置文件配置数据不合法或配置文件不存在，将会弹出弹窗提示用户，并询问是否需要
创建并重置配置文件。然后以默认配置信息运行
'''

'''
1234567890123456789012345678901234567890123456789012345678901234567890123456789012345678901234567890
                             ^30                           ^60               80^
'''

import json
import logging

import error




logger = logging.getLogger(__name__)


config_file = './config.json'  # 配置文件的文件名



def get_config_msg_and_handle(config_file = config_file) -> dir:
    '''获取配置信息并处理一些错误，当config_file文件缺失时，将会创建
    此文件并在其中插入默认配置信息

    如果config_file文件存在，将会读取此json信息并返回（通常返回一个字
    典，如果其中储存的信息不是字典或损坏，也会被设置为默认配置信息），
    否则返回默认配置信息
    '''
    file_state: int = 0  # 标志文件状态

    try:    # 尝试从json文件中获取配置数据
        with open(config_file, mode='r', encoding='utf-8') as f:
            config_msg_dict = json.load(f)
    except FileNotFoundError:
        file_state = 1  # 标志文件不存在
        logger.error('! FileNotFoundError配置文件%s不存在', config_file)
        file_is_good = False
    except json.decoder.JSONDecodeError:    # json中的python数据不合法（如少了一个引号）
        file_state = 2  # 标志着数据损坏
        logger.error('! json.decoder.JSONDecodeError配置文件%s中的数据损坏，不能解析为Python数据', config_file)
        file_is_good = False
    else:  # 没有错误
        if isinstance(config_msg_dict, dict) and (config_msg_dict.keys() == default_config().keys()):
        # 当config_msg_dict是一个字典且键和默认配置字典的键相同(没有多或少元素)时
        # 当前一项为False时，and不会检查后一项。即，只有前一项为True即config_msg_dict是一个字典时才会
        # 执行行后一项，防止了config_msg_dict不是字典而使.keys()报错
            default = default_config()
            if all( [ isinstance(config_msg_dict[key], type(default[key]))   for key in default.keys()] ):
                # 前面一个if已经确认了 config_msg_dict 和默认配置信息 default 的键相等，这个if使用all和
                # isinstance 确认 config_msg_dict 的每一个键的数据都和 default 的相同键数据类型相等
                # 比如，默认配置信息 default['占用端口类型'] 是int，就要保证config_msg_dict['占用端口
                # 类型'] 也是int

                ##### ---文件信息正常，返回文件中的配置信息--
                file_state = 0  # 文件正常
                logger.info('@ %s配置信息读取成功，当前配置信息：%s', config_file, config_msg_dict)
                return config_msg_dict
            else:
                file_state = 2  # 数据损坏（数据类型不匹配）
                logger.error('! 配置文件%s中的字典为%s，为键提供的值类型错误', config_file, config_msg_dict)

        else:  # 不是字典或字典的键与需要提供的键不符
            file_state = 2  # 数据损坏
            logger.error('! 配置文件%s中的数据损坏，信息%s(%s)不是字典，或字典的键与默认配置字典的键不匹配',
                         type(config_file), config_msg_dict.__repr__())

    ##### 弹窗提示用户，并提供正式的处理
    msg: dict = {1: f'配置文件{config_file}不存在',
                 2: f'配置文件{config_file}中的数据损坏',}

    from tkinter import messagebox
    do_what = messagebox.askyesnocancel('!配置文件错误!', f'''! 错误：{msg[file_state]}

我可以自动为您创建并重置配置文件，并恢复默认信息，您可以
Yes-----自动创建配置文件，恢复默认信息，并以默认配置信息运行程序
No------不处理配置信息，以默认配置运行程序
Cancel--不运行程序''')

    if   do_what is True:  # 用户选择yes，自动创建并恢复配置文件，添加默认信息
        logger.info('    -@ 依用户选择，自动创建并恢复配置文件，提供默认配置信息')
        create_format_json_file(file_name=config_file, data=default_config())
        return default_config()
    elif do_what is False: # 用户选择No，以默认配置运行程序，不处理
        logger.info('    -@ 依用户选择，不处理配置文件，以默认配置信息运行程序')
        return default_config()
    elif do_what is None:  # 用户选择关闭程序
        logger.info('    -@ 依用户选择，关闭程序')
        from sys import exit
        exit()

def default_config() -> dict:
    '''返回默认配置信息（字典），用于重置备份默认信息时调用'''
    return {
        '数据库地址': './databases/test_database.sqlite',
        '占用端口'  : 56789,
        '连接池大小': 5,
    }

def create_format_json_file(file_name: str, data: any):
    with open(file_name, mode='w', encoding='utf-8') as f:
        json.dump(data, f, indent=4, ensure_ascii=False)    # indent=4 让每一个层级前面多出4个空格
                                                            # ensure_ascii=False 防止非ASCII字符被转译




project_config: dict = get_config_msg_and_handle()  # 获取配置信息，提供给所有需要的模块
