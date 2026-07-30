'''
sql.py
用于实现sqlite3数据库有关功能，方便信息读取


'''

import sqlite3
import queue    # queue.Queue FIFO(先进先出)队列
import threading
import logging

import error
import config



logger = logging.getLogger(__name__)


class SQLiteConnectionPool:
    '''SQLite连接池    当程序需要关闭时，请调用.close()关闭所以连接'''
    def __init__(self, db_path: str, max_connection: int):
        self.db_path = db_path
        self.max_connection = max_connection
        self._queue  = queue.Queue(maxsize = max_connection)  # Queue队列的实例
        self.lock = threading.Lock()    # 生成一把锁

        # 检查数据库文件是否存在
        try :
            with open(db_path, mode='r'):
                pass
        except FileNotFoundError:
            raise error.DatabaseFileNotFound(f'！数据库文件 {self.db_path} 不存在，请打开配置程序 "配置与备份" 更改设置')

        # 预先创建连接，放到队列中
        for _ in range(max_connection):
            conn = sqlite3.connect(db_path)
            self._queue.put(conn)    # Queue.put()向队列末尾添加连接

    def get(self) -> sqlite3.connect:
        '''从连接池获取一个连接'''
        try:
            # Queue.get()从队列中获取一个项目，timeout参数设置超时时间为1秒
            conn = self._queue.get(timeout = 1)
            return conn
        except :
            # 获取超时，返回一个新sqlite3连接。队列满了返回错误由self.return处理
            with self.lock:  # 获取锁，with语句结束后会被with自动释放
                return sqlite3.connect(self.db_path)

    def ret(self, conn: sqlite3.connect):
        '''将连接归还到连接池'''
        if conn is None:
            return

        try:
            conn.execute('SELECT 1')  # 检查连接是否有效
            conn.rollback()           # 如果之前有错误，回滚rollback。如果
                                      # 没有事物，rollback也是无操作的。确
                                      # 保没有未完成的事物
            self._queue.put(conn, block=False)  # block=Flase 当队列已满时
        except Exception:
            # 只要有任何异常（SELECT失败、队列已满、其他错误），都视为连接不可用
            try :
                conn.close()
            except:
                pass    # 不创建新连接，创建新连接由 get() 负责

    def close(self):
        '''关闭所有连接，释放资源。当关闭程序时应当调用它'''
        while not self._queue.empty():
            try:
                conn = self._queue.get()
                conn.close()
            except:
                pass
        logger.info('U 关闭进程池')

    def refresh(self):
        '''关闭所有连接，重新创建所有新的连接加入队列'''
        self.close()  # 关闭所有连接

        # 创建新的连接，填满队列
        for _ in range(self.max_connection):
            conn = sqlite3.connect(self.db_path)
            self._queue.put(conn)    # Queue.put()向队列末尾添加连接




# SQLite连接池
logger.info('U 创建连接池')

try:
    pool = SQLiteConnectionPool(
                                db_path=config.project_config['数据库地址'],
                                max_connection=config.project_config['连接池大小']
                               )
except error.DatabaseFileNotFound as e:    # 数据库文件不存在
    logger.error('!U 连接池创建失败：数据库文件 %s 不存在', config.project_config['数据库地址'])
    from tkinter import messagebox
    messagebox.showerror('数据库文件不存在', f'{e.__class__.__name__}: {e.__str__()}')

    if messagebox.askyesno('自动创建数据库文件', f'是否要尝试为您在 {config.project_config['数据库地址']} 创建数据库文件'):
        # 如果用户需要我们自动创建数据库文件
        logger.info('db 依用户选择，调用sql_database_maker.make()自动创建数据库文件')
        try:
            import sql_database_maker
            sql_database_maker.make(config.project_config['数据库地址'])
        except Exception as e:
            logger.error('    !db 数据库文件创建失败%s: %s', e.__class__.__name__, e.__str__())
            messagebox.showerror('数据库文件创建错误', f'{e.__class__.__name__}: {e.__str__()}')
        else:
            logger.info('db 自动创建数据库成功')
            messagebox.showinfo('数据库文件创建成功', f'数据库文件创建成功！请重启程序')

    logger.info('$ 程序终止\n')
    from sys import exit
    exit()    # 终止程序




def sql_execuate(command: str, values: tuple = (),
                 pool = pool) -> list[ tuple[int, str, str|None, str|None] ]:
    '''封装了一段代码，自动处理连接的获取、使用、归还，用于减少如
    get_userdata_use_phonenumber等函数的样板代码，也可以直接使用

    注：此函数没有使用conn.commit()提交，不能用于添加和修改数据库数据
    '''
    conn = pool.get()     # 从连接池申请一个连接
    cur  = conn.cursor()  # 创建一个游标

    try:
        if values:
            cur.execute(command, values)
        else:
            cur.execute(command)
    except Exception as e:    # 正确处理错误
        cur.close()
        conn.rollback()  # 出错必须回滚，清除事务状态
        pool.ret(conn)   # 归还连接

        raise e

    rows = cur.fetchall()    # 获取返回信息

    cur.close()       # 关闭游标
    pool.ret(conn)    # 归还连接
    return rows

def get_all_users_msg() -> list[ tuple[int, str, str|None, str|None] ]:
    return sql_execuate('SELECT * FROM vip_users')

def select(
           values: tuple[int|None, str|None, str|None, str|None]
          ) -> list[ tuple[int, str, str|None, str|None] ]:
    '''
    专门用于search界面的搜索，接受一个长度为4的元组，元组格式为：
        (电话号码，用户名，添加时间，备注)
    元素允许为空，如果全部为空，则返回空列表
    此方法会用此元组中不为空的数据自动生成查询语句并查询，返回查询结果
    '''
    if all([not bool(item) for item in values]):  # 全是空值
        #return []
        raise error.DataError('请提供至少一个信息')    # 这个错误是为了给用户提供提示

    execuate_cmd = 'SELECT * FROM vip_users WHERE'
    first_add    = True

    def check_first_and_add():
        '''检查上层变量first_add，如果为True,证明为第一次调用，返回''，否则返回' add' '''
        nonlocal first_add
        if first_add:
            first_add = False
            return ''
        return ' and'

    if values[0]:  # 电话号码非空
        execuate_cmd += (check_first_and_add() + ' phone_number=?')
    if values[1]:  # 姓名非空
        execuate_cmd += (check_first_and_add() + ' vip_user_name=?')
    if values[2]:  # 添加时间非空
        execuate_cmd += (check_first_and_add() + ' add_time=?')
    if values[3]:  # 备注非空
        execuate_cmd += (check_first_and_add() + ' note=?')

    the_values = tuple([item for item in values if item])
    logger.info('    ~ [sql.select]: cur.execute(\'%s\', %s)', execuate_cmd, the_values)

    return sql_execuate(execuate_cmd, tuple([item for item in values if item]))

def insert(values: tuple[int, str, str|None, str|None]):
    '''
    向数据库中插入数据

    接受一个元组，元组格式应为：
        (电话号码: int， 用户名: str , 添加时间: str|None， 备注: str|None)
    '''
    if len(values) != 4:
        raise error.Debug(f'[Debug from sql.insert]: 传参的元组长度应为4，实际为{values}')
    if not isinstance(values[0], int):    # 电话号码不是整型
        raise error.Debug('[Debug from sql.insert]: 传入的电话号码不为整型')
    if not values[1]:     # 提供用户名为空
        raise error.NullUserName('用户名不能为空')

    conn = pool.get()     # 从连接池申请一个连接
    cur  = conn.cursor()  # 创建一个游标

    try :
        cur.execute('insert into vip_users values (?, ?, ?, ?)', values)
    except sqlite3.IntegrityError as e:
        cur.close()
        conn.rollback()  # 出错必须回滚，清除事务状态
        pool.ret(conn)   # 归还连接

        error_msg = e.__str__()    # 通过访问错误实例的__str__()获取错误信息，或者str(e)也行
        if 'UNIQUE constraint failed: vip_users.phone_number' in error_msg:  # 此电话号码已存在
            raise error.SQLError('该电话号码已经存在，不能输入已存在的号码')
        if 'NOT NULL constraint failed: vip_users.vip_user_name' in error_msg:  # 用户名为空（前
                                                                                # 面已经检测过一遍）
            raise error.NullUserName('用户名不能为空')
    else :  # 插入操作执行成功
        cur.close()
        conn.commit()  # 提交
        pool.ret(conn) # 归还连接

        logger.info('    ~ [sql.insert]: cur.execute(\'insert into vip_users values (?, ?, ?, ?)\', %s)', values)

def delete(values: tuple[int|None, str|None, str|None, str|None]) -> None:
    '''提供使用者的任意一个或多个信息，将符合信息的数据删除
    (电话号码，用户名，添加时间，备注)

    一些帮助信息会通过错误传递出来，请捕获异常获取此信息显示给用户
    '''
    if all([not bool(item) for item in values]):  # 全是空值
        raise error.DataError('请提供至少一个信息')

    ######## 生成待执行sql语句
    execuate_cmd = 'DELETE FROM vip_users WHERE'
    first_add    = True

    def check_first_and_add():
        '''检查上层变量first_add，如果为True,证明为第一次调用，返回''，否则返回' add' '''
        nonlocal first_add
        if first_add:
            first_add = False
            return ''
        return ' and'

    if values[0]:  # 电话号码非空
        execuate_cmd += (check_first_and_add() + ' phone_number=?')
    if values[1]:  # 姓名非空
        execuate_cmd += (check_first_and_add() + ' vip_user_name=?')
    if values[2]:  # 添加时间非空
        execuate_cmd += (check_first_and_add() + ' add_time=?')
    if values[3]:  # 备注非空
        execuate_cmd += (check_first_and_add() + ' note=?')

    ######## sql语句执行
    conn = pool.get()     # 从连接池申请一个连接
    cur  = conn.cursor()  # 创建一个游标

    try:
        the_values = tuple([item for item in values if item])
        cur.execute(execuate_cmd, the_values)
    except Exception as e:    # 出现错误，处理问题防止连接池污染
        cur.close()
        conn.rollback()
        pool.ret(conn)

        raise e  # 向上提起异常，以供Debug
    else:
        cur.close()
        conn.commit()  # 必须提交
        pool.ret(conn)

        logger.info('    ~ [sql.delete]: cur.execute(\'%s\', %s)', execuate_cmd, the_values)

def update(phone_num: int, set: tuple[str|None, str|None, str|None]) -> None:
    '''
    通过提供的主键（电话号码phone_num: int）修改行数据，set是修改的数据
        set: tuple[用户姓名: str|None, 添加时间: str|None, 备注: str|None]
    如果set的元素都是None，将不会做任何事，报错 error.DataError, 其中的信息应作为
    提示信息告诉用户

    set中不为None的元素将会使对应的行数据的列被修改成这个值，如
    set == ('李阿姨', None, None) 会使号码为phone_num的用户用户姓名被修改为'李阿姨'

    注：修改功能不能修改主键(phone_number)，当检查到用户修改的信息中提供了电话号码
        且电话号码与原电话号码不符时，应当提取此电话号码的数据，删除此行数据，插入
        一条只修改了电话号码的数据，然后对此数据进行修改。其中每一步都应在try-except
        执行，出错返回每一步对应的弹窗

        在update数据时，让用户确认的弹窗信息应为'修改...为...'
        在用户修改号码执行上述操作时，弹窗信息应为'删除...插入...'（单靠这个函数不能实现此功能）
        以暗示底层实现
    '''
    if not phone_num:  # 必须提供主键电话号码，以查询信息
        raise error.NullPhoneNumber('必须提供待修改用户的电话号码')

    if all([not bool(item) for item in set]):  # 全是空值
        raise error.DataError('请提供至少一个信息')  # 这个信息应该提示给用户

    ######## 生成待执行sql语句
    execuate_cmd = 'UPDATE vip_users SET'
    first_add    = True

    def check_first_and_add():
        '''检查上层变量first_add，如果为True,证明为第一次调用，返回''，否则返回' add' '''
        nonlocal first_add
        if first_add:
            first_add = False
            return ''
        return ','

    if set[0]:  # 姓名非空
        execuate_cmd += (check_first_and_add() + ' vip_user_name=?')
    if set[1]:  # 添加时间非空
        execuate_cmd += (check_first_and_add() + ' add_time=?')
    if set[2]:  # 备注非空
        execuate_cmd += (check_first_and_add() + ' note=?')

    execuate_cmd += ' WHERE phone_number=?'
    ######## sql语句执行
    conn = pool.get()     # 从连接池申请一个连接
    cur  = conn.cursor()  # 创建一个游标

    try:
        the_set = tuple([item for item in set if item] + [phone_num])
        cur.execute(execuate_cmd, the_set)
    except Exception as e:    # 出现错误，处理问题防止连接池污染
        cur.close()
        conn.rollback()
        pool.ret(conn)

        raise e  # 向上提起异常，以供Debug
    else :
        cur.close()
        conn.commit()
        pool.ret(conn)

        logger.info('    ~ [sql.update]: cur.execute(\'%s\', %s)', execuate_cmd, the_set)
