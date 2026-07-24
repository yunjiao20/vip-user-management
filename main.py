#!/bin/python3
'''
main.py
'''
from tkinter import messagebox
from sys import exit
import logging

import config
import error



def main():
    # 查看端口是否被占用，端口被占用则认为已经存在一个程序实例，停止运行
    try:
        import port_occupy
    except error.PortIsOccupied as e:  # 使用一个弹窗向用户提示信息
        messagebox.showwarning('端口被占用', f'此程序已经有一个实例正在运行\n\n检测到端\
口{config.config_msg['占用端口']}已经被占用，如果你设置的"占用端口"大于或等于9000，那\
么很有可能此程序己经有一个实例正在运行。如果你确定此程序没有运行，那么可能是有其他程序\
使用了这个端口。请修改congfig.txt文件中的"占用端口"，将其换成一个没有其他程序使用的端口')
        raise e    # 停止程序
        return


    ### ----- 仅当确认程序仅有一个实例，才开始运行 -----
    # 定义根日志信息（仅当程序应该运行）
    logging.basicConfig(filename='log/log.log', filemode='a', encoding='utf-8',
                        format='%(asctime)s - %(levelname)s - %(name)s :  %(message)s',
                        level=logging.DEBUG)
                        # level=logging.DEBUG 确保所有层级的信息都会输出
    logger = logging.getLogger(__name__)

    # 每日备份和完整备份
    import backuper
    backuper.auto_full_backup_when_true_time()  # 必须先进行完整备份
    backuper.auto_daily_backup()    # 每日备份

    # 为用户开启gui界面
    logger.info('$ 程序开始运行')

    import gui    # 开启gui界面

    logger.info('$ 程序终止\n')



if __name__ == '__main__':
    main()
