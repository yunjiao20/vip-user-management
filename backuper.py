'''
backuper.py

auto_full_backup_when_true_time每到每月的1日、10日、20日，进行完整备份，
备份文件以backup-2026_7_22.sqlite的格式被添加到 databases_backup/ 目录下

auto_daily_backup进行每日备份，每日备份仅有一个文件，每日第一次打开时，如不满足
完整备份条件，进行此备份。

auto_full_backup_when_true_time的调用必须在auto_daily_backup前面，因为它们
都依赖一个json_file判断是否已经备份。如果auto_daily_backup在前面，那么
auto_full_backup_when_true_time将永远不会执行
'''

import time
import json
import shutil    # 使用shutil.copy函数复制文件
import logging

import error
from config import project_config
import data_conversion



logger = logging.getLogger(__name__)

daily_backup_filename: str = './databases_backup/daily_backup.sqlite'  # 每日备份的文件名
full_json_file : str = './databases_backup/full_backup_time.json'  # 保存上次独立备份日期的json文件
daily_json_file: str = './databases_backup/daily_backup_time.json' # 保存每日备份的日期，确认今天是否备份了
backup_day_in_mouth: tuple = (1, 10, 20)  # 每月的多少号要进行备份

def check_json_file(json_file: str) -> str:
    '''检查保存信息的json文件是否存在，并返回文件中保存的信息'''
    try:
        with open(json_file, mode='r', encoding='utf-8') as f:
            data = json.load(f)  # 取出上一次存放到json中的字符串
        return data

    except:   # 没有此文件
        with open(json_file, mode='w', encoding='utf-8') as f:
            json.dump(
                data_conversion.get_format_time(), f
            )   # 创建文件并将今天的日期写入文件
        return None


def auto_full_backup_when_true_time(backup_day_in_mouth = backup_day_in_mouth,
                                    json_file = full_json_file):
    '''当每月的backup_day_in_mouth（默认是tuple(1, 10, 20)）日进行完整备份'''
    if time.localtime().tm_mday not in backup_day_in_mouth:  # 当前日期不在该备份日期内
        return    # 不进行备份

    if check_json_file(json_file) == data_conversion.get_format_time():    # 上次备份日期是今日
        return    # 今天已经备份过，不重复备份

    ### 进行备份
    print('完整备份.........', end='', flush=True)

    now = time.localtime()
    new_file = f'databases_backup/vipusers-backup_{now.tm_year}-{now.tm_mon}-{now.tm_mday}.sqlite'

    success = None
    try:
        shutil.copy(project_config['数据库地址'], new_file)
    except Exception as e:
        print('失败')
        logger.error('完整备份失败，错误%s: %s', e.__class__.__name__, e.__str__())
        success = False
    else:
        print('完成')
        logger.info('进行完整备份，备份地址%s', new_file)
        success = True

    ### 更新json文件中的日期
    if success:
        with open(json_file, mode='w', encoding='utf-8') as f:
            json.dump(
                data_conversion.get_format_time(), f
            )


def auto_daily_backup(file = daily_backup_filename, json_file = daily_json_file):
    '''当今天没有备份时，进行每日备份'''
    if check_json_file(json_file) == data_conversion.get_format_time():    # 上次备份日期是今日
        return    # 今天已经备份过，不重复备份


    print('每日备份.........', end='', flush=True)

    success = None
    try:
        shutil.copy(project_config['数据库地址'], file)
    except Exception as e:
        print('失败')
        logger.error('每日备份失败，错误%s: %s', e.__class__.__name__, e.__str__())
        success = False
    else:
        print('完成')
        logger.info('进行每日备份，备份地址%s', file)
        success = True

    ### 更新json文件中的日期
    if success:
        with open(json_file, mode='w', encoding='utf-8') as f:
            json.dump(
                data_conversion.get_format_time(), f
            )



def backup_to(copy_file: str,
              to       : str) -> bool:
    '''
    不影响自动备份的行为，将当前使用的数据库文件复制到指定目录，成功则返回True,
    否则报错。报错error.BackupError封装了较详细的提示信息，请直接将其返回给用户。
    而shutil.copy其它的可能报错（如SameFileError‌、‌IsADirectoryError‌）并不常见，
    会直接返回此报错信息
    '''
    logger.info('    ~ 函数backup_to()尝试备份数据库到 %s', to)

    now = time.localtime()
    new_file = f'vipusers-backup_{now.tm_year}-{now.tm_mon}-{now.tm_mday}.sqlite'

    print(f'尝试复制 {project_config["数据库地址"]} 到 {to}...', end='', flush=True)
    try:
        shutil.copy(copy_file, f'{to}/{new_file}')
    except FileNotFoundError as e:
        print('失败')
        logger.error('      - !backup_to()备份失败!错误: %s: %s', e.__class__.__name__, e.__str__())
        raise error.BackupError('数据库文件不存在，也可能是您提供了不存在的路径')
    except PermissionError as e:
        print('失败')
        logger.error('      - !backup_to()备份失败!错误: %s: %s', e.__class__.__name__, e.__str__())
        raise error.BackupError('权限不足，如果您使用windows，也有可能是目标文件正在被其它程序使用')
    except Exception as e:
        print('失败')
        logger.error('      - !backup_to()备份失败!错误: %s: %s', e.__class__.__name__, e.__str__())
        raise e
    else:
        print('成功')
        logger.info('       - 备份成功，备份地址: %s/%s', to, new_file)
        return True

def restore(backup_file: str):
    '''接受一个参数，为一个备份文件的地址。这个备份文件将会覆盖数据库文件，而不
    改变数据库文件的名字'''

    # 检查文件是否存在
    try:
        with open(backup_file, mode='r'):
            pass
    except FileNotFoundError:
        raise error.DatabaseFileNotFound(f'备份文件{backup_file}不存在')

    # 检查文件是否是数据库文件
    try:
        import sqlite3
        with sqlite3.connect(backup_file) as conn:
            conn.execute('SELECT phone_number FROM vip_users')
    except sqlite3.OperationalError as e:
        raise error.ProjectBaseException(f'{path}不是合法的 vip用户数据 备份文件（sqlite3.OperationalError: {e.__str()}')
    except sqlite3.DatabaseError:
        raise error.DatabaseFileNotFound(f'{backup_file}不是一个数据库文件')


    # 开始恢复，复制备份文件覆盖当前数据库文件
    logger.info('    ~ 函数restore()尝试恢复数据库备份%s到数据库文件%s', backup_file, project_config['数据库地址'])
    print(f'尝试恢复备份{backup_file}到数据库文件{project_config['数据库地址']}...', end='', flush=True)
    try:
        shutil.copy(backup_file, project_config['数据库地址'])
    except FileNotFoundError as e:
        print('失败')
        logger.error('      - !恢复数据库备份失败!错误: %s: %s', e.__class__.__name__, e.__str__())
        raise error.BackupError('数据库文件不存在，也可能是您提供了不存在的路径')
    except PermissionError as e:
        print('失败')
        logger.error('      - !恢复数据库备份失败!错误: %s: %s', e.__class__.__name__, e.__str__())
        raise error.BackupError('权限不足，如果您使用windows，也有可能是目标文件正在被其它程序使用')
    except shutil.SameFileError as e:
        print('失败')
        logger.error('      - !恢复数据库备份失败!错误: %s: %s', e.__class__.__name__, e.__str__())
        raise error.BackupError('您提供的备份文件和数据库文件是同一个文件')
    except Exception as e:
        print('失败')
        logger.error('      - !恢复数据库备份失败!错误: %s: %s', e.__class__.__name__, e.__str__())
        raise e
    else:
        print('成功')
        logger.info('       - 数据库备份恢复成功')
        return True

