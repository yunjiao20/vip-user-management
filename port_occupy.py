'''
port_occupy.py
检查端口是否被占用并占用端口，用于保证程序同时仅被打开一次

此程序导入时自动创建一个线程占用端口，如果此端口已被占用，则程序返回
异常error.PortIsOccupied。

    import error

    try :
        import port_occupy
    except error.PortIsOccupied:
        -snip-  # 已经存在另一个程序实例，给用户提示信息并终止实例
'''

import socket
import threading
import time
import logging

import config
import error



# 这个使用线程保证占用
def check_and_occupy_port(host: str, port: int):
    '''检测端口是否被占用，如没有则占用端口。有则此线程终止，通过thread.is_alive
    查看此线程是否存活来判断端口是否被占用

    如 thread.is_alive == True 线程存活，端口成功占用
    当 thread.is_alive == False线程终止，端口被其他程序占用，此程序已经有其他实例运行'''
    s = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
    # socket.AF_INET指定地址使用ipv4，socket.SOCK_STREAM指定流式套接字，默认使用TCP

    try:

        s.bind((host, port))    # 绑定地址和端口
        s.listen(0)    # 启动监听，0表示不接受连接
        while True:    # 使用死循环保持线程存活
            time.sleep(6000)
    except :    # 端口被占用报错，捕获错误防止
        pass
    finally:    # 释放资源
        s.close()


logger = logging.getLogger(__name__)

logger.info('\\ 创建守护线程，尝试占用端口%s', config.project_config['占用端口'])
# 创建线程对象，args传入位置参数
thread = threading.Thread(target=check_and_occupy_port,
                     args=('localhost', config.project_config['占用端口']))
thread.daemon = True   # 设为守护线程，以仅在程序生命周期内执行
thread.start()    # 运行进程


time.sleep(.5)    # 暂停0.5秒，给线程充足的时间报错并终止
if not thread.is_alive():  # 线程仍在运行thread.is_alive()返回True，线程终止返回False
    logger.error('    ! 端口%s已被占用', config.project_config['占用端口'])
    raise error.PortIsOccupied(f'端口{config.project_config["占用端口"]}已被占用')
logger.info('    \\ 占用端口%s的守护线程成功存活', config.project_config['占用端口'])
