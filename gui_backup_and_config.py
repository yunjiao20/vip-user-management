'''
gui_backup-and-config.py

提供一个GUI界面，用于简化备份、恢复与配置信息
'''

import tkinter as tk
from tkinter import ttk
from tkinter import filedialog
from tkinter import messagebox
import logging

import error
import config



try:  # 检查主程序是否运行
    import port_occupy
except error.PortIsOccupied:
    print('端口被占用，主程序可能运行，终止')
    import sys
    sys.exit()

logging.basicConfig(filename='log/log.log', filemode='a', encoding='utf-8',
                    format='%(asctime)s - %(levelname)s - %(name)s :  %(message)s',
                    level=logging.DEBUG)
                    # level=logging.DEBUG 确保所有层级的信息都会输出
logger = logging.getLogger('<gui_backup-and-config.py>')





def get_file_path(initial_dir = './') -> str:
    '''打开一个gui获取文件的地址，起始地址默认为出现程序所在目录，可通过initial_dir参数
    修改默认起始地址'''
    return filedialog.askopenfilename(initialdir=initial_dir, title="选择数据库文件（.sqlite）")



###### GUI大量复用gui.py的代码

# 创建主窗口
root = tk.Tk()
root.title("vip用户管理程序")
root.geometry('800x500')
# 创建PanedWindow控件
pane = ttk.PanedWindow(root, orient=tk.HORIZONTAL)  # 水平分割
pane.pack(fill=tk.BOTH, expand=True)  # 使用fill和expand使PanedWindow充满整个窗口
# 创建两个框架并添加到PanedWindow中
left_frame  = ttk.Frame(pane)      # 左侧功能界面
right_frame = ttk.Frame(pane)     # 右侧控制界面，使用按钮切换左侧界面
pane.add(left_frame, weight=10)   # weight是按比例分配，这里宽度left_frame:right_frame = 10:1
pane.add(right_frame, weight=1)

submit_button = None    # 用于保存左侧界面的提交按钮实例

##### 右侧按钮界面
def create_right_page():
    '''创建右侧按钮区域'''
    # 清除右侧可能存在的旧控件
    for widget in right_frame.winfo_children():
        widget.destroy()

    ttk.Label(right_frame, text='其他功能').pack(padx=5, pady=5)
    # 右侧框架中的按钮
    # padx、pady设置水平和竖直方向的间隔，fill=tk.X填满水平方向
    ttk.Button(right_frame, text="快速备份", command=fast_backup).pack(
                pady=5, fill=tk.X, padx=5)
    ttk.Button(right_frame, text="备份", command=backup).pack(
                pady=5, fill=tk.X, padx=5)
    ttk.Button(right_frame, text="恢复", command=restore).pack(
                pady=5, fill=tk.X, padx=5)

def fast_backup():
    '''快速备份 ———— 弹出一个弹窗询问用户，然后将数据库文件备份到默认备份'''
    if messagebox.askyesno('是否快速备份', '快速备份将会把备份放到本目录下的 databases_backup/ 目录下，你确定要继续吗'):
        import backuper

        try:
            backuper.backup_to(
                copy_file=config.project_config['数据库地址'],
                to='./databases_backup'
            )
        except Exception as e:
            messagebox.showerror('备份时错误', e.__str__())
        else:
            messagebox.showinfo('备份成功', '备份成功  ៷>ᴗ<៷    ')

def backup():
    '''备份sqlite数据库到用户选择的目录下'''
    dir_path = filedialog.askdirectory(initialdir='./databases_backup', title='数据库文件将备份到（目录）')

    if dir_path:    # 用户提供了目录
        try:
            import backuper
            backuper.backup_to(
                copy_file=config.project_config['数据库地址'],
                to=dir_path
            )
        except Exception as e:
            messagebox.showerror('备份时错误', e.__str__())
        else:
            messagebox.showinfo('备份成功', '备份成功  ៷>ᴗ<៷    ')

def restore():
    '''依托用户选择的备份文件，恢复sqlite数据库的信息'''

    # 获取备份文件
    file_path = filedialog.askopenfilename(initialdir='./databases_backup', title='请选择备份文件（.sqlite）')

    if file_path:
        if messagebox.askyesnocancel('确认恢复', '备份文件将覆盖当前使用的数据库，当前所有的数据都将还原成备份文件中的备份数据。你确定要继续吗？如果您没有为当前数据库进行备份，结果可能是不可逆的'):
            try:
                import backuper
                backuper.restore(backup_file = file_path)
            except Exception as e:
                messagebox.showerror('恢复备份失败', e.__str__())
            else:
                messagebox.showinfo('恢复成功', '备份恢复成功  ៷>ᴗ<៷    ')


##### 左侧配置信息界面（只用于修改配置信息，只有一个界面）
def create_left_config_page():
    '''创建左侧配置区域'''

    ###### --数据处理函数-- ######
    def select_db_path():
        '''提供一个gui界面，让用户数据库地址'''
        path = get_file_path()

        if path:  # 只有用户提供了路径才加入输入框中
            left_frame.entry_db_path.delete(0, tk.END)  # 先清空输入框里面的信息
            left_frame.entry_db_path.insert(0, path)

        del path


    def get_occupy_port() -> int:
        '''获取占用端口（实际上检查是否是整型，且非0）'''
        try:
            port = int(left_frame.entry_occupy_port.get())
        except ValueError:
            raise error.DataError('!!! 占用端口必须是数字 !!!')
        else:
            if port == 0:
                raise error.DataError('!!! 占用端口不能为0 !!!')
            elif 0 < port <= 65536:
                return port
            else:
                raise error.DataError('!!! 端口号应在0～65536之间，一般应大于1024 !!!')

    def get_conn_pool_size() -> int:
        '''获取最大连接池大小（实际上检查是否是整型，且非0）'''
        try:
            port = int(left_frame.entry_conn_pool_size.get())
        except ValueError:
            raise error.DataError('!!! 连接池大小必须是数字 !!!')
        else:
            if port != 0:
                return port
            else:
                raise error.DataError('!!! 连接池大小不能为0 !!!')

    def get_all_datas() -> dict:
        '''获取所有输入框中处理好的数据，向用户提示信息'''
        try:
            return {
                '数据库地址': get_db_path(),
                '占用端口'  : get_occupy_port(),
                '连接池大小': get_conn_pool_size(),
            }
        except error.ProjectBaseException as e:
            prompt_msg.set(e.__str__())  # 向用户提示信息

    ###### --按钮需要的方法-- ######
    def get_db_path() -> str:
        '''从输入框中获取地址'''
        path = left_frame.entry_db_path.get()

        if not path:   # path为空
            raise error.DatabaseFileNotFound('!!! sqlite数据库文件不能为空 !!!')

        ### 检查用户选择的文件是否存在
        try:
            with open(path, mode='r'):
                pass
        except FileNotFoundError:
            raise error.DatabaseFileNotFound(f'!!! 您提供的数据库文件不存在 !!!')

        ### 检查此文件是否是sqlite数据库文件
        try:
            import sqlite3
            with sqlite3.connect(path) as conn:
                conn.execute('SELECT phone_number FROM vip_users')
        except sqlite3.OperationalError as e:
            raise error.ProjectBaseException(f'{path}不是合法的 vip用户数据 备份文件\n（sqlite3.OperationalError: {e.__str__()}）')
        except sqlite3.DatabaseError:
            raise error.DatabaseFileNotFound(f'{path}不是一个sqlite3数据库文件')

        else:   # 此文件存在且是一个合法的数据库文件
            return path


    def clear_entry():
        '''清空输入框的内容'''
        for entry in [left_frame.entry_db_path,
                      left_frame.entry_occupy_port,
                      left_frame.entry_conn_pool_size]:
            entry.delete(0, tk.END)     # 清空输入框，删除索引0到tk.END(输入框
        del entry                       # 末尾)之间的所有内容

    def default_config():
        '''向输入框中插入默认设置信息'''
        clear_entry()  # 先清空所有输入框信息
        default = config.default_config()  # 获取默认信息
        left_frame.entry_db_path.insert(0, default['数据库地址'])
        left_frame.entry_occupy_port.insert(0, default['占用端口'])
        left_frame.entry_conn_pool_size.insert(0, default['连接池大小'])
        del default

    def submit():
        '''提交数据，获取数据并加入配置文件'''
        datas = get_all_datas()

        if datas:  # 只有有数据才创建文件处理
            if messagebox.askyesno('写入配置信息', f'你确定要向配置文件写入 {datas} 吗？'):
                config.create_format_json_file(
                    file_name = config.config_file,  data = datas
                )
                prompt_msg.set('配置信息写入成功 ៷>ᴗ<៷')
                messagebox.showinfo('成功配置', '配置信息写入成功 ៷>ᴗ<៷    ')
            else:
                prompt_msg.set('已取消配置信息写入')
        else:
            pass

    left_frame.submit = submit    # 绑定left_frame，以便在外面调用



    # column 1 (输入框所在列) 需要横向拉伸
    left_frame.grid_columnconfigure(1, weight=1)
    # row 6 (提示信息所在行) 需要纵向拉伸，占满所有剩余的纵向空间
    left_frame.grid_rowconfigure(6, weight=1)

    # 第0行，提示信息
    ttk.Label(left_frame, text="配置信息").grid(
                column=0, columnspan=3, row=0, pady=10, sticky='n')  # 居中显示

    ### 获取用户输入
    # 第1行，获取数据库地址
    ttk.Label(left_frame, text="数据库地址: ").grid(column=0, row=1, sticky="e", padx=(5, 5))
    left_frame.entry_db_path = ttk.Entry(left_frame, width=50)
    left_frame.entry_db_path.grid(column=1, row=1, sticky="ew", pady=(0, 5), padx=(0, 5))
    left_frame.entry_db_path.focus()    # 初始聚焦到这个输入框
    ttk.Button(left_frame, text="选择路径", command=select_db_path).grid(
        column=2, row=1, sticky="w", padx=(0, 5))

    # 第2行，程序占用端口
    ttk.Label(left_frame, text="占用端口: ").grid(column=0, row=2, sticky="e", padx=(5, 5))
    left_frame.entry_occupy_port = ttk.Entry(left_frame, width=50)
    left_frame.entry_occupy_port.grid(column=1, row=2, sticky="ew", pady=(0, 5), padx=(0, 5))
    ttk.Label(left_frame, text="（只能是数字）").grid(
        column=2, row=2, sticky="w", padx=(0, 5))

    # 第3行，连接池大小
    ttk.Label(left_frame, text="连接池大小: ").grid(column=0, row=3, sticky="e", padx=(5, 5))
    left_frame.entry_conn_pool_size = ttk.Entry(left_frame, width=50)
    left_frame.entry_conn_pool_size.grid(column=1, row=3, sticky="ew", pady=(0, 5), padx=(0, 5))
    ttk.Label(left_frame, text="（只能是数字）").grid(
        column=2, row=3, sticky="w", padx=(0, 5))

    # 第4行，动态提示信息 (使用 StringVar)
    prompt_msg = tk.StringVar(root)
    prompt_msg.set('请提供配置信息')
    # 使用 foreground 颜色让用户更容易注意到提示
    lbl_prompt = tk.Label(left_frame, textvariable=prompt_msg, foreground='red')  # 因为ttk.Label在这里出现了字体无法显示问题（边框可以），将ttk.Label改为tk.Label，其颜色支持更稳定
    lbl_prompt.grid(column=0, columnspan=3, row=4, sticky='ew', pady=20)

    # 第5行，创建一个frame，建立3个按钮
    buttons_frame = ttk.Frame(left_frame)
    buttons_frame.grid(column=0, columnspan=3, row=5, sticky='ew')
    buttons_frame.grid_columnconfigure((0, 1, 2), weight=1)  # 设置列的权重，使按钮平均分布空间

    ttk.Button(buttons_frame, text='清空', command=clear_entry).grid(column=0, row=2, sticky='s')
    ttk.Button(buttons_frame, text='默认设置', command=default_config).grid(column=1, row=2, sticky='s')

    global submit_button
    submit_button = ttk.Button(buttons_frame, text='提交', command=submit).grid(column=2, row=2, sticky='s')

    # 第6行，一些提示信息
    ttk.Label(left_frame, foreground='green', text='''注：
        1.  数据库地址是保存vip用户信息的sqlite3数据库文件的地址，请不要随便选择文件
        2.  占用端口应大于1024，在0～65536之间。如果此端口被其他程序占用，请换一个没有其他程序使用的端口
        3.  连接池大小应在1～10之间，太大会提高程序资源占用
''', ).grid(column=0, columnspan=3, row=6, sticky='w', padx=5)



def focus_next_window(event):
    '''聚焦到当前聚焦控件的下一个控件'''
    event.widget.tk_focusNext().focus()
    return "break"    # 显式返回'break'可以阻止tk自动跳转，如Tab默认行为是跳到下一个控件
def focus_prev_window(event):
    '''获取当前窗口的前一个窗口并聚焦'''
    for widget in event.widget.master.winfo_children():
        if widget.winfo_id() == event.widget.winfo_id():
            widget.tk_focusPrev().focus()
            return "break"
    return "break"





def main():
    create_right_page()
    create_left_config_page()
    root.mainloop()
main()
