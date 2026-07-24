'''
gui.py
提供了vip用户管理的gui界面，导入即运行，请在需要运行时延迟导入
'''
import tkinter as tk
from tkinter import ttk
from tkinter import messagebox
import logging

import error
import data_conversion
import sql
'''
12345678901234567890123456789012345678901234567890123456789012345678901234567890
                             ^30                           ^60                 ^80
'''

logger = logging.getLogger(__name__)



# 创建主窗口
root = tk.Tk()
root.title("vip用户管理程序")
root.geometry('800x500')
# 创建PanedWindow控件
pane = ttk.PanedWindow(root, orient=tk.HORIZONTAL)  # 水平分割
pane.pack(fill=tk.BOTH, expand=True)  # 使用fill和expand使PanedWindow充满整个窗口
# 创建两个框架并添加到PanedWindow中
left_frame = ttk.Frame(pane)      # 左侧功能界面
right_frame = ttk.Frame(pane)     # 右侧控制界面，使用按钮切换左侧界面
pane.add(left_frame, weight=10)   # weight是按比例分配，这里宽度left_frame:right_frame = 10:1
pane.add(right_frame, weight=1)

# 保存当前界面标识的全局变量，有'search', 'select_and_change', 'add', 'show_all', 'del'五种
# 信息，分别对应4个界面。当一个左侧界面被创建时，将修改此变量以标志当前为此界面，以在切换界面时
# 提示save_current_page_data如何保存当前界面信息
current_left_page = ''
# 缓存当前界面输入框的值，以在切换界面后保留上次输入框的信息以便下次恢复
page_data_cache = {
    'search_page'  : ['', '', '', ''],  # 搜索页：号码，姓名，时间，备注
    'add_user_page': ['', '', '', ''],  # 添加页：号码，姓名，时间，备注
    'delete_page'  : ['', '', '', ''],  # 删除页：号码，姓名，时间，备注
    'select_and_change_page': ['', '', '', '', ''],  # 修改页：旧号码，号码，姓名，时间，备注
}



# 当窗口被关闭时进行清理工作
def on_closing():
    '''执行清理工作，关闭所有数据库连接和'''
    # -snip-
    print('关闭sql连接......', end='', flush=True)
    sql.pool.close()  # 关闭连接池中sql连接
    root.destroy()    # 必须手动调用 destroy 才能关闭窗口
    print('完成')
# 窗口关闭时调用
root.protocol("WM_DELETE_WINDOW", on_closing)



def clear_left_frame():
    '''清空 left_frame 中的所有子控件，防止页面切换时控件叠加'''
    for widget in left_frame.winfo_children():
        widget.destroy()
    # 重置网格配置，防止旧配置影响新页面
    for i in range(10): # 假设最大行数
        left_frame.grid_rowconfigure(i, weight=0)
    for i in range(5):  # 假设最大列数
        left_frame.grid_columnconfigure(i, weight=0)

    root.unbind('<Return>')  # 此函数同时解绑回车键

def save_current_page_data():
    '''根据 current_left_page 保存当前界面的输入数据到缓存'''
    global current_left_page
    if current_left_page == 'search':
        # 注意：这里需要能访问到搜索页的 Entry 控件
        # 为了简化，我们可以尝试通过 left_frame 查找特定名称的控件，或者在创建时绑定到全局变量
        # 这里采用更稳健的方式：在创建页面时，将 Entry 对象注册到一个临时全局字典或列表中
        try:
            page_data_cache['search_page'][0] = left_frame.page_s_entry_phone_num.get()
            page_data_cache['search_page'][1] = left_frame.page_s_entry_name.get()
            page_data_cache['search_page'][2] = left_frame.page_s_entry_add_time.get()
            page_data_cache['search_page'][3] = left_frame.page_s_entry_note.get()
        except Exception as e:
            raise e
    elif current_left_page == 'select_and_change':
        try:
            page_data_cache['select_and_change_page'][0] = left_frame.page_sc_entry_phone_num_will_changed.get()
            page_data_cache['select_and_change_page'][1] = left_frame.page_sc_entry_phone_num.get()
            page_data_cache['select_and_change_page'][2] = left_frame.page_sc_entry_name.get()
            page_data_cache['select_and_change_page'][3] = left_frame.page_sc_entry_add_time.get()
            page_data_cache['select_and_change_page'][4] = left_frame.page_sc_entry_note.get()
        except Exception as e:
            raise e
    elif current_left_page == 'add':
        try:
            page_data_cache['add_user_page'][0] = left_frame.page_a_entry_phone_num.get()
            page_data_cache['add_user_page'][1] = left_frame.page_a_entry_name.get()
            page_data_cache['add_user_page'][2] = left_frame.page_a_entry_add_time.get()
            page_data_cache['add_user_page'][3] = left_frame.page_a_entry_note.get()
        except Exception as e:
            raise e
    elif current_left_page == 'del':
        try:
            page_data_cache['delete_page'][0] = left_frame.page_d_entry_phone_num.get()
            page_data_cache['delete_page'][1] = left_frame.page_d_entry_name.get()
            page_data_cache['delete_page'][2] = left_frame.page_d_entry_add_time.get()
            page_data_cache['delete_page'][3] = left_frame.page_d_entry_note.get()
        except Exception as e:
            raise e
    elif current_left_page == 'show_all':
        pass  # 这个界面不用缓存
    else:  # 出现预料之外的数据，报错以便调试
        raise error.ProjectBaseException(f'[Debug: from gui.save_current_page_data] 出现不合法数据：current_left_page=={current_left_page}')

def switch_page(page_func):
    '''统一页面切换入口，保存当前界面数据并调用传入的界面创建函数切换界面'''
    if current_left_page:  # 保存当前页面数据
        save_current_page_data()

    # 页面标识的更新和左侧界面的清空由界面显示函数处理
    page_func()  # 界面函数在右侧按钮使用时使用 lambda: switch_page(select_page) 手动传入界面函数



##### 右侧按钮界面
def create_right_page():
    '''创建右侧按钮区域'''
    # 清除右侧可能存在的旧控件
    for widget in right_frame.winfo_children():
        widget.destroy()

    # 右侧框架中的按钮
    # padx、pady设置水平和竖直方向的间隔，fill=tk.X填满水平方向
    ttk.Button(right_frame, text="搜索", command=lambda: switch_page(search_page)).pack(
                pady=5, fill=tk.X, padx=5)    # 使用switch_page搭配界面函数保存上一个界面信息并切换界面
    ttk.Button(right_frame, text="搜索与修改", command=lambda: switch_page(select_and_change_page)).pack(
                pady=5, fill=tk.X, padx=5)
    ttk.Button(right_frame, text="添加", command=lambda: switch_page(add_user_page)).pack(
                pady=5, fill=tk.X, padx=5)
    ttk.Button(right_frame, text="移除", command=lambda: switch_page(delete_page)).pack(
                pady=5, fill=tk.X, padx=5)
    ttk.Button(right_frame, text="显示所有", command=lambda: switch_page(show_all_users_page)).pack(
                pady=5, fill=tk.X, padx=5)



#######################################################################
########## search_page()、select_and_change_page()、         ##########
########## add_user_page()、show_all_users_page()、
#          delete_page()是          ##########
########## 左侧框架可以出现的界面，由右侧按钮切换。清空旧有  ##########
########## 控件和修改全局界面标识由以上界面创建函数自行处理  ##########
#######################################################################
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

# 下面是正式页面
def search_page():
    '''搜索用户的界面，是左侧默认显示的界面'''
    clear_left_frame()  # 先清空左侧框架，避免多次调用导致控件重叠

    global current_left_page
    current_left_page = 'search'  # 修改界面标识，给界面信息缓存程序提供信息

    # 本界面使用的方法
    def clear_entry():
        '''清空输入框的内容'''
        for entry in [left_frame.page_s_entry_phone_num,
                      left_frame.page_s_entry_name,
                      left_frame.page_s_entry_add_time,
                      left_frame.page_s_entry_note]:
            entry.delete(0, tk.END)     # 清空输入框，删除索引0到tk.END(输入框
                                        # 末尾)之间的所有内容
    def search():
        '''搜索，当按下‘搜索’按钮时开始获取输入框信息搜索并更新列表框'''
        page_s_all_entry_data = get_all_entry_data()

        logger.info('# 搜索信息 - [号码: "%s", 姓名: "%s", 添加时间: "%s", 备注: "%s"]',
                    page_s_all_entry_data[0], page_s_all_entry_data[1], page_s_all_entry_data[2],
                    page_s_all_entry_data[3])    # 调试信息

        try:
            # 搜索符合要求的信息
            select_datas: list[tuple] = sql.select((
                data_conversion.get_phone_number_from_entry(page_s_all_entry_data[0], allow_null=True),
                data_conversion.get_name_from_entry(        page_s_all_entry_data[1], allow_null=True),
                data_conversion.get_time_from_entry(        page_s_all_entry_data[2]),
                data_conversion.get_note_from_entry(        page_s_all_entry_data[3])
            ))
        except error.ProjectBaseException as e:
            page_s_prompt_msg.set(e.__str__())    # 向用户提供提示信息
        else:
            page_s_prompt_msg.set('')    # 清空错误信息
            # 加入列表框的是格式化的字符串数据
            if select_datas:
                show_in_listbox = [
                    f'{data_conversion.phone_num_format(datas[0])}    {datas[1]}    {datas[2]}    {datas[3]}'\
                        for datas in select_datas
                ]
                update_listbox(show_in_listbox)    # 更新列表框
            else:  # 没有符合条件的信息，提示用户
                page_s_prompt_msg.set('没有符合条件的项')
                update_listbox([])    # 清空列表框

    def get_all_entry_data() -> tuple[str]:
        '''获取所有输入框的数据（均是str型），封装在一个元组中返回
        数据顺序: (用户号码, 姓名, 添加时间, 备注)
        如: (' 134 7129 8933', '李奶奶 ', '2026  6 29', '年纪比较小')'''
        return (
                    left_frame.page_s_entry_phone_num.get(),
                    left_frame.page_s_entry_name.get(),
                    left_frame.page_s_entry_add_time.get(),
                    left_frame.page_s_entry_note.get(),
                )
    def update_listbox(select_datas: list[str]):
        '''更新列表框。接受一个处理好的、元素均为字符串的列表，将其元素写入到列表框中'''
        page_s_mylist.delete(0, tk.END)  # 清空
        page_s_mylist.insert(tk.END, '______号码______|_姓名_|_注册日期_|______备注______')

        for data in select_datas:
            page_s_mylist.insert(tk.END, data)




    ### --- 布局开始 ---

    # 配置 left_frame 的网格权重，这是控件显示的关键 （此处采纳了文心ai的建议）
    # column 1 (输入框所在列) 需要横向拉伸
    left_frame.grid_columnconfigure(1, weight=1)
    # row 7 (提示信息所在行) 需要纵向拉伸，占满所有剩余的纵向空间
    left_frame.grid_rowconfigure(7, weight=1)


    # 第0行，提示信息
    ttk.Label(left_frame, text="搜索用户信息：输入一个或多个用户信息以搜索").grid(
                column=0, columnspan=3, row=0, pady=10, sticky='n')  # 居中显示

    ### 获取用户输入
    # 第1行，获取手机号码
    ttk.Label(left_frame, text="号码: ").grid(column=0, row=1, sticky="e", padx=(5, 5))
        # row第几行，column第几列，sticky贴着那一边
    left_frame.page_s_entry_phone_num = ttk.Entry(left_frame, width=50)  # 创建输入框，使用left_frame.xxx
                                                                         # 将变量绑到left_frame上，以便在
                                                                         # 其他函数中使用left_frame.xxx访问
    left_frame.page_s_entry_phone_num.grid(column=1, row=1, sticky="ew", pady=(0, 5), padx=(0, 5))  # 显示
    left_frame.page_s_entry_phone_num.insert(0, page_data_cache['search_page'][0])  # 回填缓存数据
    left_frame.page_s_entry_phone_num.focus()    # 初始聚焦到这个输入框
    ttk.Label(left_frame, text="（不可重复，一般只用填这里，允许空格）").grid(
        column=2, row=1, sticky="w", padx=(0, 5))

    # 第2行，获取vip用户姓名
    ttk.Label(left_frame, text="姓名: ").grid(column=0, row=2, sticky="e", padx=(5, 5))
    left_frame.page_s_entry_name = ttk.Entry(left_frame, width=50)
    left_frame.page_s_entry_name.grid(column=1, row=2, sticky="ew", pady=(0, 5), padx=(0, 5))
    left_frame.page_s_entry_name.insert(0, page_data_cache['search_page'][1])  # 回填缓存数据
    ttk.Label(left_frame, text="（所有空格将被忽略）").grid(column=2, row=2, sticky="w", padx=(0, 5))

    # 第3行，获取用户添加时间
    ttk.Label(left_frame, text="添加时间: ").grid(column=0, row=3, sticky="e", padx=(5, 5))
    left_frame.page_s_entry_add_time = ttk.Entry(left_frame, width=50)
    left_frame.page_s_entry_add_time.grid(column=1, row=3, sticky="ew", pady=(0, 5), padx=(0, 5))
    left_frame.page_s_entry_add_time.insert(0, page_data_cache['search_page'][2])
    ttk.Label(left_frame, text="（请使用空格区分年月日，如: 2026 7 3）").grid(
        column=2, row=3, sticky="w", padx=(0, 5))

    # 第4行，获取备注信息
    ttk.Label(left_frame, text="备注:").grid(column=0, row=4, sticky="e", padx=(5, 5))
    left_frame.page_s_entry_note = ttk.Entry(left_frame, width=50)
    left_frame.page_s_entry_note.grid(column=1, row=4, sticky="ew", pady=(0, 5), padx=(0, 5))
    left_frame.page_s_entry_note.insert(0, page_data_cache['search_page'][3])

    # 第5行，动态提示信息 (使用 StringVar)
    page_s_prompt_msg = tk.StringVar(root)
    page_s_prompt_msg.set('请提供至少一个信息')
    # 使用 foreground 颜色让用户更容易注意到提示
    page_s_lbl_prompt = tk.Label(left_frame, textvariable=page_s_prompt_msg, foreground='red')  # 因为ttk.Label在这里出现了字体无法显示问题（边框可以），将ttk.Label改为tk.Label，其颜色支持更稳定
    page_s_lbl_prompt.grid(column=0, columnspan=3, row=5, sticky='ew', pady=5)

    # 第6行，'清空'和'搜索'按钮
    ttk.Button(left_frame, text="清空", command=clear_entry).grid(
        column=1, row=6, padx=30, pady=10, sticky='w'
    )
    ttk.Button(left_frame, text="搜索", command=search).grid(
        column=1, row=6, padx=30, pady=10, sticky='e'
    )

    # 第7行，表格与滚动条
    # 关键：Listbox 和 Scrollbar 必须正确关联并占据剩余空间
    page_s_sb = tk.Scrollbar(left_frame, orient=tk.VERTICAL)
    page_s_sb.grid(column=2, row=7, sticky="ns", padx=(0, 5), pady=(0, 5))

    page_s_mylist = tk.Listbox(left_frame, yscrollcommand = page_s_sb.set, height=10)  # 没有设置height,滚动条将会没有高度
    page_s_mylist.grid(column=0, columnspan=2, row=7, sticky="nsew", padx=(5, 0), pady=(0, 5))
        # sticky="nsew"占满所有指定区域  # columnspan表示从第column行横跨到columnspan行，占满

    page_s_sb.config(command = page_s_mylist.yview )

    # 初始化列表内容，输出提示信息。
    page_s_mylist.insert(tk.END, '______号码______|_姓名_|_注册日期_|______备注______')
    page_s_mylist.grid(column=0, columnspan=2, row=7, sticky="nsew")



    ######## 绑定回车键，回车时进行搜索
    def on_key_Enter_press(event):
        search()    # 当点击Enter时，进行搜索
    root.bind('<Return>', on_key_Enter_press)

    ######## 绑定键盘事件到输入框，使它们可以通过Tab和上下箭头键切换焦点
    # 本界面的Enter键的功能和方法
    def focus_first_entry(event):
        left_frame.page_s_entry_phone_num.focus_set()    # 聚焦到第一个输入框
        return 'break'  # 显式返回'break'可以阻止tk自动跳转，如Tab默认行为是跳到下一个控件

    left_frame.page_s_entry_phone_num.bind('<Tab>' , focus_next_window)
    left_frame.page_s_entry_phone_num.bind('<Down>', focus_next_window)

    left_frame.page_s_entry_name.bind(     '<Up>'  , focus_prev_window)
    left_frame.page_s_entry_name.bind(     '<Down>', focus_next_window)
    left_frame.page_s_entry_name.bind(     '<Tab>' , focus_next_window)

    left_frame.page_s_entry_add_time.bind( '<Up>'  , focus_prev_window)
    left_frame.page_s_entry_add_time.bind( '<Down>', focus_next_window)
    left_frame.page_s_entry_add_time.bind( '<Tab>' , focus_next_window)

    left_frame.page_s_entry_note.bind(     '<Up>'  , focus_prev_window)
    left_frame.page_s_entry_note.bind(     '<Tab>' , focus_first_entry)



def add_user_page():
    '''添加新用户的界面'''
    clear_left_frame()  # 先清空左侧框架，避免多次调用导致控件重叠

    global current_left_page
    current_left_page = 'add'  # 修改界面标识，给界面信息缓存程序提供信息

    # 本界面使用的方法
    def clear_entry():
        '''清空输入框的内容'''
        for entry in [left_frame.page_a_entry_phone_num,
                      left_frame.page_a_entry_name,
                      left_frame.page_a_entry_add_time,
                      left_frame.page_a_entry_note]:
            entry.delete(0, tk.END)     # 清空输入框，删除索引0到tk.END(输入框
                                        # 末尾)之间的所有内容
    def insert():
        '''插入用户，当按下'添加'按钮时，获取输入框信息并尝试添加用户'''
        page_a_all_entry_data = get_all_entry_data()



        try:
            # 尝试插入信息
            msg: str =  str(data_conversion.get_phone_number_from_entry(page_a_all_entry_data[0], allow_null=False)) + '    '\
                     +  str(data_conversion.get_name_from_entry(        page_a_all_entry_data[1], allow_null=False)) + '    '\
                     +  str(data_conversion.get_time_from_entry(        page_a_all_entry_data[2]) \
                                if page_a_all_entry_data[2].replace(' ', '') else data_conversion.get_format_time()) + '    '\
                     +  str(data_conversion.get_note_from_entry(        page_a_all_entry_data[3]))

            if messagebox.askyesno('确认添加', f'你确定要添加信息\n    {msg}\n吗?'):

                logger.info('# 添加信息 - [号码: "%s", 姓名: "%s", 添加时间: "%s", 备注: "%s"]',
                        page_a_all_entry_data[0], page_a_all_entry_data[1], page_a_all_entry_data[2],
                        page_a_all_entry_data[3])    # 调试信息

                sql.insert((
                    data_conversion.get_phone_number_from_entry(page_a_all_entry_data[0], allow_null=False),
                    data_conversion.get_name_from_entry(        page_a_all_entry_data[1], allow_null=False),
                    data_conversion.get_time_from_entry(        page_a_all_entry_data[2]) \
                            if page_a_all_entry_data[2].replace(' ', '') else data_conversion.get_format_time(),
                    data_conversion.get_note_from_entry(        page_a_all_entry_data[3]),
                ))# 第[2]元素的意思是，当page_a_all_entry_data[2]时间除了空格外就没有其他字符了，就
                  # 获取当前年月日(get_format_time())作为添加时间

                page_a_prompt_msg.set('(ﾉ´ヮ`) ﾉ*: ･ﾟ✧  添加成功  ៷>ᴗ<៷')

            else:
                page_a_prompt_msg.set('已取消添加')

        except error.ProjectBaseException as e:
            page_a_prompt_msg.set(e.__str__())    # 向用户提供提示信息


    def get_all_entry_data() -> tuple[str]:
        '''获取所有输入框的数据（均是str型），封装在一个元组中返回
        数据顺序: (用户号码, 姓名, 添加时间, 备注)
        如: (' 134 7129 8933', '李奶奶 ', '2026  6 29', '年纪比较小')'''
        return (
                    left_frame.page_a_entry_phone_num.get(),
                    left_frame.page_a_entry_name.get(),
                    left_frame.page_a_entry_add_time.get(),
                    left_frame.page_a_entry_note.get(),
                )

    ### --- 布局开始 ---
    # 这里大量复用了search界面的代码

    # column 1 (输入框所在列) 需要横向拉伸
    left_frame.grid_columnconfigure(1, weight=1)
    # row 7 (提示信息所在行) 需要纵向拉伸，占满所有剩余的纵向空间
    left_frame.grid_rowconfigure(7, weight=1)


    # 第0行，提示信息
    ttk.Label(left_frame, text="添加用户信息：提供用户信息以添加到数据库中").grid(
                column=0, columnspan=3, row=0, pady=10, sticky='n')  # 居中显示

    ### 获取用户输入
    # 第1行，获取手机号码
    ttk.Label(left_frame, text="号码: ").grid(column=0, row=1, sticky="e", padx=(5, 5))
        # row第几行，column第几列，sticky贴着那一边
    left_frame.page_a_entry_phone_num = ttk.Entry(left_frame, width=50)  # 创建输入框，使用left_frame.xxx
                                                                         # 将变量绑到left_frame上，以便在
                                                                         # 其他函数中使用left_frame.xxx访问
    left_frame.page_a_entry_phone_num.grid(column=1, row=1, sticky="ew", pady=(0, 5), padx=(0, 5))  # 显示
    left_frame.page_a_entry_phone_num.insert(0, page_data_cache['add_user_page'][0])  # 回填缓存数据
    left_frame.page_a_entry_phone_num.focus()    # 初始聚焦到这个输入框
    ttk.Label(left_frame, text="（必填）").grid(
        column=2, row=1, sticky="w", padx=(0, 5))

    # 第2行，获取vip用户姓名
    ttk.Label(left_frame, text="姓名: ").grid(column=0, row=2, sticky="e", padx=(5, 5))
    left_frame.page_a_entry_name = ttk.Entry(left_frame, width=50)
    left_frame.page_a_entry_name.grid(column=1, row=2, sticky="ew", pady=(0, 5), padx=(0, 5))
    left_frame.page_a_entry_name.insert(0, page_data_cache['add_user_page'][1])  # 回填缓存数据
    ttk.Label(left_frame, text="（必填）").grid(column=2, row=2, sticky="w", padx=(0, 5))

    # 第3行，获取用户添加时间
    ttk.Label(left_frame, text="添加时间: ").grid(column=0, row=3, sticky="e", padx=(5, 5))
    left_frame.page_a_entry_add_time = ttk.Entry(left_frame, width=50)
    left_frame.page_a_entry_add_time.grid(column=1, row=3, sticky="ew", pady=(0, 5), padx=(0, 5))
    left_frame.page_a_entry_add_time.insert(0, page_data_cache['add_user_page'][2])
    ttk.Label(left_frame, text="（选填，不填默认为今日）").grid(
        column=2, row=3, sticky="w", padx=(0, 5))

    # 第4行，获取备注信息
    ttk.Label(left_frame, text="备注:").grid(column=0, row=4, sticky="e", padx=(5, 5))
    left_frame.page_a_entry_note = ttk.Entry(left_frame, width=50)
    left_frame.page_a_entry_note.grid(column=1, row=4, sticky="ew", pady=(0, 5), padx=(0, 5))
    left_frame.page_a_entry_note.insert(0, page_data_cache['add_user_page'][3])
    ttk.Label(left_frame, text="（选填）").grid(
        column=2, row=4, sticky="w", padx=(0, 5))

    # 第5行，动态提示信息 (使用 StringVar)
    page_a_prompt_msg = tk.StringVar(root)
    page_a_prompt_msg.set('请提供至少一个信息')
    # 使用 foreground 颜色让用户更容易注意到提示
    page_a_lbl_prompt = tk.Label(left_frame, textvariable=page_a_prompt_msg, foreground='red')  # 因为ttk.Label在这里出现了字体无法显示问题（边框可以），将ttk.Label改为tk.Label，其颜色支持更稳定
    page_a_lbl_prompt.grid(column=0, columnspan=3, row=5, sticky='ew', pady=5)

    # 第6行，'清空'和'搜索'按钮
    ttk.Button(left_frame, text="清空", command=clear_entry).grid(
        column=1, row=6, padx=30, pady=10, sticky='w'
    )
    ttk.Button(left_frame, text="添加", command=insert).grid(
        column=1, row=6, padx=30, pady=10, sticky='e'
    )

    # 第7行，一些帮助信息
    ttk.Label(left_frame, foreground='green', text='''注：
        1. “号码”必须是11位，中间可以有空格，所有空格最后都会被忽略
        2. “姓名”中的空格都将被忽略
        3. “添加时间”中年月日应该使用空格分隔，如 2026  7  9，使用斜杠分割如 2026/7/9 也可以
        4. “备注”左右两侧的空格将会被忽略，但中间的空格不会，为了查询方便，请不要在备注信息中添加空格

        5. “号码”是唯一的，不能输入已存在的号码
        6. 如果你没有提供时间，系统将会默认今天为添加时间并自动添加
''', ).grid(column=0, columnspan=3, row=7, sticky='w', padx=5)



    ######## 绑定键盘事件到输入框，使它们可以通过Tab和上下箭头键切换焦点
    # 本界面的Enter键的功能和方法
    def focus_first_entry(event):
        left_frame.page_a_entry_phone_num.focus_set()    # 聚焦到第一个输入框
        return 'break'  # 显式返回'break'可以阻止tk自动跳转，如Tab默认行为是跳到下一个控件

    left_frame.page_a_entry_phone_num.bind('<Tab>' , focus_next_window)
    left_frame.page_a_entry_phone_num.bind('<Down>', focus_next_window)

    left_frame.page_a_entry_name.bind(     '<Up>'  , focus_prev_window)
    left_frame.page_a_entry_name.bind(     '<Down>', focus_next_window)
    left_frame.page_a_entry_name.bind(     '<Tab>' , focus_next_window)

    left_frame.page_a_entry_add_time.bind( '<Up>'  , focus_prev_window)
    left_frame.page_a_entry_add_time.bind( '<Down>', focus_next_window)
    left_frame.page_a_entry_add_time.bind( '<Tab>' , focus_next_window)

    left_frame.page_a_entry_note.bind(     '<Up>'  , focus_prev_window)
    left_frame.page_a_entry_note.bind(     '<Tab>' , focus_first_entry)



def delete_page():
    '''搜索用户的界面，是左侧默认显示的界面'''
    clear_left_frame()  # 先清空左侧框架，避免多次调用导致控件重叠

    global current_left_page
    current_left_page = 'del'  # 修改界面标识，给界面信息缓存程序提供信息

    # 本界面使用的方法
    def clear_entry():
        '''清空输入框的内容'''
        for entry in [left_frame.page_d_entry_phone_num,
                      left_frame.page_d_entry_name,
                      left_frame.page_d_entry_add_time,
                      left_frame.page_d_entry_note]:
            entry.delete(0, tk.END)     # 清空输入框，删除索引0到tk.END(输入框
                                        # 末尾)之间的所有内容
    def delete():
        '''询问用户，并删除所有符合条件的信息'''
        page_d_all_entry_data = get_all_entry_data()

        try:
            item_will_delete = sql.select((
                data_conversion.get_phone_number_from_entry(page_d_all_entry_data[0], allow_null=True),
                data_conversion.get_name_from_entry(        page_d_all_entry_data[1], allow_null=True),
                data_conversion.get_time_from_entry(        page_d_all_entry_data[2]),
                data_conversion.get_note_from_entry(        page_d_all_entry_data[3])
            ))    # 使用搜索功能获取即将被删掉的项

            if not item_will_delete:    # 没有满足条件而即将被删除的行，向用户提示信息，不执行询问删除操作
                raise error.DataError('没有符合条件的项')
                return    # 终止执行，不执行询问删除操作

            if messagebox.askyesno('确认删除', f'你确定要删除：{data_conversion.pop_up_user_datas_list(
                item_will_delete
            )}共{len(item_will_delete)}项吗？其结果可能是不可逆的'):

                logger.info('# 删除信息 - [号码: "%s", 姓名: "%s", 添加时间: "%s", 备注: "%s"]',
                        page_d_all_entry_data[0], page_d_all_entry_data[1], page_d_all_entry_data[2],
                        page_d_all_entry_data[3])    # 调试信息

                sql.delete((
                    data_conversion.get_phone_number_from_entry(page_d_all_entry_data[0], allow_null=True),
                    data_conversion.get_name_from_entry(        page_d_all_entry_data[1], allow_null=True),
                    data_conversion.get_time_from_entry(        page_d_all_entry_data[2]),
                    data_conversion.get_note_from_entry(        page_d_all_entry_data[3])
                ))    # 删除一切符合要求的项

                page_d_prompt_msg.set('(ﾉ´ヮ`) ﾉ*: ･ﾟ✧  删除成功  ៷>ᴗ<៷')    # 向用户显示删除成功信息


            else: # 用户没有删除（点击'NO'或关闭弹窗）
                page_d_prompt_msg.set('已取消删除')

        except error.ProjectBaseException as e:
            page_d_prompt_msg.set(e.__str__())    # 向用户提供提示信息


    def get_all_entry_data() -> tuple[str]:
        '''获取所有输入框的数据（均是str型），封装在一个元组中返回
        数据顺序: (用户号码, 姓名, 添加时间, 备注)
        如: (' 134 7129 8933', '李奶奶 ', '2026  6 29', '年纪比较小')'''
        return (
                    left_frame.page_d_entry_phone_num.get(),
                    left_frame.page_d_entry_name.get(),
                    left_frame.page_d_entry_add_time.get(),
                    left_frame.page_d_entry_note.get(),
                )



    ### --- 布局开始 ---

    # 配置 left_frame 的网格权重，这是控件显示的关键 （此处采纳了文心ai的建议）
    # column 1 (输入框所在列) 需要横向拉伸
    left_frame.grid_columnconfigure(1, weight=1)


    # 第0行，提示信息
    ttk.Label(left_frame, text="删除用户信息：输入一个或多个信息，将所有符合条件的项移除").grid(
                column=0, columnspan=3, row=0, pady=10, sticky='n')  # 居中显示

    ### 获取用户输入
    # 第1行，获取手机号码
    ttk.Label(left_frame, text="号码: ").grid(column=0, row=1, sticky="e", padx=(5, 5))
        # row第几行，column第几列，sticky贴着那一边
    left_frame.page_d_entry_phone_num = ttk.Entry(left_frame, width=50)  # 创建输入框，使用left_frame.xxx
                                                                         # 将变量绑到left_frame上，以便在
                                                                         # 其他函数中使用left_frame.xxx访问
    left_frame.page_d_entry_phone_num.grid(column=1, row=1, sticky="ew", pady=(0, 5), padx=(0, 5))  # 显示
    left_frame.page_d_entry_phone_num.insert(0, page_data_cache['delete_page'][0])  # 回填缓存数据
    left_frame.page_d_entry_phone_num.focus()    # 初始聚焦到这个输入框
    ttk.Label(left_frame, text="（不可重复，一般只用填这里，允许空格）").grid(
        column=2, row=1, sticky="w", padx=(0, 5))

    # 第2行，获取vip用户姓名
    ttk.Label(left_frame, text="姓名: ").grid(column=0, row=2, sticky="e", padx=(5, 5))
    left_frame.page_d_entry_name = ttk.Entry(left_frame, width=50)
    left_frame.page_d_entry_name.grid(column=1, row=2, sticky="ew", pady=(0, 5), padx=(0, 5))
    left_frame.page_d_entry_name.insert(0, page_data_cache['delete_page'][1])  # 回填缓存数据
    ttk.Label(left_frame, text="（所有空格将被忽略）").grid(column=2, row=2, sticky="w", padx=(0, 5))

    # 第3行，获取用户添加时间
    ttk.Label(left_frame, text="添加时间: ").grid(column=0, row=3, sticky="e", padx=(5, 5))
    left_frame.page_d_entry_add_time = ttk.Entry(left_frame, width=50)
    left_frame.page_d_entry_add_time.grid(column=1, row=3, sticky="ew", pady=(0, 5), padx=(0, 5))
    left_frame.page_d_entry_add_time.insert(0, page_data_cache['delete_page'][2])
    ttk.Label(left_frame, text="（请使用空格区分年月日，如: 2026 7 3）").grid(
        column=2, row=3, sticky="w", padx=(0, 5))

    # 第4行，获取备注信息
    ttk.Label(left_frame, text="备注:").grid(column=0, row=4, sticky="e", padx=(5, 5))
    left_frame.page_d_entry_note = ttk.Entry(left_frame, width=50)
    left_frame.page_d_entry_note.grid(column=1, row=4, sticky="ew", pady=(0, 5), padx=(0, 5))
    left_frame.page_d_entry_note.insert(0, page_data_cache['delete_page'][3])

    # 第5行，动态提示信息 (使用 StringVar)
    page_d_prompt_msg = tk.StringVar(root)
    page_d_prompt_msg.set('请提供至少一个信息')
    # 使用 foreground 颜色让用户更容易注意到提示
    page_d_lbl_prompt = tk.Label(left_frame, textvariable=page_d_prompt_msg, foreground='red')  # 因为ttk.Label在这里出现了字体无法显示问题（边框可以），将ttk.Label改为tk.Label，其颜色支持更稳定
    page_d_lbl_prompt.grid(column=0, columnspan=3, row=5, sticky='ew', pady=5)

    # 第6行，'清空'和'搜索'按钮
    ttk.Button(left_frame, text="清空", command=clear_entry).grid(
        column=1, row=6, padx=30, pady=10, sticky='w'
    )
    ttk.Button(left_frame, text="删除", command=delete).grid(
        column=1, row=6, padx=30, pady=10, sticky='e'
    )




    ######## 绑定键盘事件到输入框，使它们可以通过Tab和上下箭头键切换焦点
    # 本界面的Enter键的功能和方法
    def focus_first_entry(event):
        left_frame.page_d_entry_phone_num.focus_set()    # 聚焦到第一个输入框
        return 'break'  # 显式返回'break'可以阻止tk自动跳转，如Tab默认行为是跳到下一个控件

    left_frame.page_d_entry_phone_num.bind('<Tab>' , focus_next_window)
    left_frame.page_d_entry_phone_num.bind('<Down>', focus_next_window)

    left_frame.page_d_entry_name.bind(     '<Up>'  , focus_prev_window)
    left_frame.page_d_entry_name.bind(     '<Down>', focus_next_window)
    left_frame.page_d_entry_name.bind(     '<Tab>' , focus_next_window)

    left_frame.page_d_entry_add_time.bind( '<Up>'  , focus_prev_window)
    left_frame.page_d_entry_add_time.bind( '<Down>', focus_next_window)
    left_frame.page_d_entry_add_time.bind( '<Tab>' , focus_next_window)

    left_frame.page_d_entry_note.bind(     '<Up>'  , focus_prev_window)
    left_frame.page_d_entry_note.bind(     '<Tab>' , focus_first_entry)



def select_and_change_page():
    '''修改项信息的界面'''
    clear_left_frame()  # 先清空左侧框架，避免多次调用导致控件重叠

    global current_left_page
    current_left_page = 'select_and_change'  # 修改界面标识，给界面信息缓存程序提供信息

    # 本界面使用的方法
    def clear_entry():
        '''清空输入框的内容'''
        for entry in [left_frame.page_sc_entry_phone_num_will_changed,
                      left_frame.page_sc_entry_phone_num,
                      left_frame.page_sc_entry_name,
                      left_frame.page_sc_entry_add_time,
                      left_frame.page_sc_entry_note]:
            entry.delete(0, tk.END)     # 清空输入框，删除索引0到tk.END(输入框
                                        # 末尾)之间的所有内容
    def show_msg_of_old_phone_num() -> bool|tuple[int, str, str|None, str|None]:
        '''查看待修改电话号码对应的信息，并显示在 page_sc_lbl_prompt_1 上。当查询失败时（包括没有
        查询结果）返回False。查询成功返回搜索结果中的元组，减少重复查询提高效率'''
        try:
            item = sql.select((
                data_conversion.get_phone_number_from_entry(
                    left_frame.page_sc_entry_phone_num_will_changed.get(), allow_null=False
                ), None, None, None
            ))
        except error.NullPhoneNumber:    # 提供更明确的报错信息
            page_sc_prompt_msg_1.set('！！！待修改的信息不能为空，请提供待修改项的电话号码！！！')
            return False
        except error.PhoneNumberFormatError as e:  # data_conversion.get_phone_number_from_entry报错
            page_sc_prompt_msg_1.set(f'！！！{e.__str__()}！！！')
            return False

        if not item:  # 如果数据库没有这个待处理的号码（查询此号码时返回空列表）
            page_sc_prompt_msg_1.set('！！！此号码不存在！！！')
            return False
        else :    # 查询返回了结果，显示给用户
            page_sc_prompt_msg_1.set(
                f'{data_conversion.phone_num_format(item[0][0])}    {item[0][1]}    {item[0][2]}    {item[0][3]}'
            )
            return item[0]

    def get_all_entry_data() -> tuple[str]:
        '''获取所有输入框的数据（均是str型），封装在一个元组中返回
        数据顺序: (用户号码, 姓名, 添加时间, 备注)
        如: (' 134 7129 8933', '李奶奶 ', '2026  6 29', '年纪比较小')'''
        return (
                    left_frame.page_sc_entry_phone_num_will_changed.get(),
                    left_frame.page_sc_entry_phone_num.get(),
                    left_frame.page_sc_entry_name.get(),
                    left_frame.page_sc_entry_add_time.get(),
                    left_frame.page_sc_entry_note.get(),
                )

    def change():
        '''开始更改'''
        old_item: tuple[int, str, str|None, str|None] = show_msg_of_old_phone_num()
        ety_datas: tuple[str, str, str, str, str]     = get_all_entry_data()

        if not old_item:  # 用户提供的待处理号码有误(show_msg_of_old_phone_num()返回False)
            page_sc_prompt_msg_2.set('！！！待修改项的电话号码有误！！！')
            return    # 终止执行

        ### ------当电话号码不需要更改时------
        try:

            if  (
                    not ety_datas[1].replace(' ', '')
                    or
                    data_conversion.get_phone_number_from_entry(ety_datas[1], allow_null=True) == old_item[0]
            ):  # 当不提供修改后电话号码(or前)，或者修改后电话号码等与旧号码相等(or后)时

                if not (
                    messagebox.askyesno('确认修改', f'你确定要将\n[{page_sc_prompt_msg_1.get()}]\n修改为\n[{
                    f"{ 
                            data_conversion.phone_num_format(old_item[0])
                        }    {
                            old_item[1] if not ety_datas[2].replace(' ', '')\
                                        else data_conversion.get_name_from_entry(ety_datas[2], allow_null=True) 
                        }    {
                            old_item[2] if not ety_datas[3].replace(' ', '')\
                                        else data_conversion.get_time_from_entry(ety_datas[3])
                        }    {
                            old_item[3] if not ety_datas[4].replace(' ', '')\
                                        else data_conversion.get_note_from_entry(ety_datas[4])
                        }"
                    }]\n吗'
                    )
                ):  # 打开一个弹窗，询问是否修改。选择NO和关闭窗口，停止执行修改
                    # 其中的if-else语句表示，如果提供信息为空，显示原信息;用户提供了信息，提供修改后信息
                    page_sc_prompt_msg_2('已取消修改')
                    return

                logger.info('# 修改信息（不修改号码，update更新即可） - [待修改号码: "%s", 新号码: "%s", 姓名: "%s", 添加时间: "%s", 备注: "%s"]',
                            ety_datas[0], ety_datas[1], ety_datas[2], ety_datas[3], ety_datas[4])    # 调试信息

                # 当电话号码不需要修改时，sql.updata足以完成修改功能
                sql.update(
                    phone_num = old_item[0],
                    set = (
                        data_conversion.get_name_from_entry(ety_datas[2], allow_null=True),
                        data_conversion.get_time_from_entry(ety_datas[3]),
                        data_conversion.get_note_from_entry(ety_datas[4]),
                    )
                )

                page_sc_prompt_msg_2.set('(ﾉ´ヮ`) ﾉ*: ･ﾟ✧  修改成功  ៷>ᴗ<៷')
                return    # 当满足条件可以被执行时，return停止下一个try-except的执行

        except error.ProjectBaseException as e:    # 向用户显示提示信息
            page_sc_prompt_msg_2.set(e.__str__())
            return



        ### ------当电话号码需要更改时------
        try:

            if messagebox.askyesno('确认修改', f'你确定要删除\n[{page_sc_prompt_msg_1.get()}]\n并添加\n[{
                f"{
                        data_conversion.phone_num_format(
                            data_conversion.get_phone_number_from_entry(ety_datas[1], allow_null=True)
                        )
                    }    {
                        old_item[1] if not ety_datas[2].replace(' ', '')\
                                    else data_conversion.get_name_from_entry(ety_datas[2], allow_null=True)
                    }    {
                        old_item[2] if not ety_datas[3].replace(' ', '')\
                                    else data_conversion.get_time_from_entry(ety_datas[3])
                    }    {
                        old_item[3] if not ety_datas[4].replace(' ', '')\
                                    else data_conversion.get_note_from_entry(ety_datas[4])
                    }"
                }]\n吗'
            ):  # 程序执行到这里，说明待修改的电话号码正确（show_msg_of_old_phone_num）、上一
                # 个try-except中的if条件不足（电话号码不相等，且不为空）没有执行，且修改号码合法（上
                # 一个try-except中的data_conversion.get_phone_number_from_entry。

                # 电话号码需要修改，需要先插入新号码数据，再删除旧号码数据

                logger.info('# 修改信息（修改号码，先insert插入新项再delete删除旧项） - [待修改号码: "%s", 号码: "%s", 姓名: "%s", 添加时间: "%s", 备注: "%s"]',
                            ety_datas[0], ety_datas[1], ety_datas[2], ety_datas[3], ety_datas[4])    # 调试信息




                try:    # 先插入新数据
                    sql.insert((
                        data_conversion.get_phone_number_from_entry(ety_datas[1], allow_null=False),
                        old_item[1] if not ety_datas[2].replace(' ', '')\
                                    else data_conversion.get_name_from_entry(ety_datas[2], allow_null=True),
                        old_item[2] if not ety_datas[3].replace(' ', '')\
                                    else data_conversion.get_time_from_entry(ety_datas[3]),
                        old_item[3] if not ety_datas[4].replace(' ', '')\
                                    else data_conversion.get_note_from_entry(ety_datas[4]),
                    ))
                except error.ProjectBaseException as e:  # 插入数据
                    page_sc_prompt_msg_2.set(f'修改失败（添加新项时）： {e.__str__()}')
                    messagebox.showerror('添加错误', f'插入新数据时出现异常\nerror.{e.__class__.__name__}: {e.__str__()}\n新数据插入失败，您的旧数据未被删除')
                    return    # 插入数据失败，不删除旧数据


                try:    # 上一个try-except插入新数据成功的基础上，删去旧号码数据
                    sql.delete((old_item[0], None, None, None))
                except error.ProjectBaseException as e:
                    page_sc_prompt_msg_2.set(f'修改失败（删除旧项时）： {e.__str__()}')
                    messagebox.showerror('删除错误', f'删除旧数据时出现异常\nerror.{e.__class__.__name__}: {e.__str__()}\n新数据插入成功，您的旧数据尚未删除')
                else:   # 运行成功
                    page_sc_prompt_msg_2.set('(ﾉ´ヮ`) ﾉ*: ･ﾟ✧  修改成功  ៷>ᴗ<៷')

            else:   # 弹窗选择NO或关闭弹窗
                page_sc_prompt_msg_2.set('已取消修改')

        except error.ProjectBaseException as e:
            page_sc_prompt_msg_2.set(e.__str__())


    ### --- 布局开始 ---

    # 配置 left_frame 的网格权重，这是控件显示的关键 （此处采纳了文心ai的建议）
    # column 1 (输入框所在列) 需要横向拉伸
    left_frame.grid_columnconfigure(1, weight=1)
    # row 11 (提示信息所在行) 需要纵向拉伸，占满所有剩余的纵向空间
    left_frame.grid_rowconfigure(11, weight=1)

    # 第0行，提示信息
    ttk.Label(left_frame, text="修改信息：通过电话号码指定一个信息，以修改它").grid(
                column=0, columnspan=3, row=0, pady=10, sticky='n')  # 居中显示

    ### 获取用户输入
    # 第1行，待修改信息提示
    ttk.Label(left_frame, text="待修改项（通过电话号码指定）").grid(column=0, columnspan=2, row=1, sticky="w", padx=(5, 5))

    # 第2行，获取待修改信息的电话号码
    ttk.Label(left_frame, text="号码: ").grid(column=0, row=2, sticky="e", padx=(5, 5))
    left_frame.page_sc_entry_phone_num_will_changed = ttk.Entry(left_frame, width=50)
    left_frame.page_sc_entry_phone_num_will_changed.grid(column=1, row=2, sticky="ew", pady=(0, 5), padx=(0, 5))  # 显示
    left_frame.page_sc_entry_phone_num_will_changed.insert(0, page_data_cache['select_and_change_page'][0])  # 回填缓存数据
    left_frame.page_sc_entry_phone_num_will_changed.focus()    # 初始聚焦到这个输入框
    ttk.Button(left_frame, text="查看内容", command=show_msg_of_old_phone_num).grid(
        column=2, row=2, sticky="w", padx=(0, 5))

    # 第3行，当点击第2行右侧的'查看'按钮时，显示待处理电话号码的项的信息
    page_sc_prompt_msg_1 = tk.StringVar(root)
    page_sc_prompt_msg_1.set('请提供待修改项的电话号码')
    # 使用 foreground 颜色让用户更容易注意到提示
    page_sc_lbl_prompt_1 = tk.Label(left_frame, textvariable=page_sc_prompt_msg_1, foreground='blue')  # 这里使用tk.Label而非ttk.Label
    page_sc_lbl_prompt_1.grid(column=0, columnspan=3, row=3, sticky='ew', pady=5)



    # 第4行，‘修改为’信息的提示
    ttk.Label(left_frame, text="修改为").grid(column=0, columnspan=2, row=4, sticky="w", padx=(5, 5))

    # 第5行，修改后的电话号码
    ttk.Label(left_frame, text="号码: ").grid(column=0, row=5, sticky="e", padx=(5, 5))
    left_frame.page_sc_entry_phone_num = ttk.Entry(left_frame, width=50)
    left_frame.page_sc_entry_phone_num.grid(column=1, row=5, sticky="ew", pady=(0, 5), padx=(0, 5))  # 显示
    left_frame.page_sc_entry_phone_num.insert(0, page_data_cache['select_and_change_page'][1])

    # 第6行，修改后的用户名
    ttk.Label(left_frame, text="姓名: ").grid(column=0, row=6, sticky="e", padx=(5, 5))
    left_frame.page_sc_entry_name = ttk.Entry(left_frame, width=50)
    left_frame.page_sc_entry_name.grid(column=1, row=6, sticky="ew", pady=(0, 5), padx=(0, 5))
    left_frame.page_sc_entry_name.insert(0, page_data_cache['select_and_change_page'][2])  # 回填缓存数据

    # 第7行，修改后的用户添加时间
    ttk.Label(left_frame, text="    添加时间: ").grid(column=0, row=7, sticky="e", padx=(5, 5))
    left_frame.page_sc_entry_add_time = ttk.Entry(left_frame, width=50)
    left_frame.page_sc_entry_add_time.grid(column=1, row=7, sticky="ew", pady=(0, 5), padx=(0, 5))
    left_frame.page_sc_entry_add_time.insert(0, page_data_cache['select_and_change_page'][3])
    ttk.Label(left_frame, text="（如: 2026 7 3）").grid(
        column=2, row=7, sticky="w", padx=(0, 5))

    # 第8行，修改后的备注信息
    ttk.Label(left_frame, text="备注:").grid(column=0, row=8, sticky="e", padx=(5, 5))
    left_frame.page_sc_entry_note = ttk.Entry(left_frame, width=50)
    left_frame.page_sc_entry_note.grid(column=1, row=8, sticky="ew", pady=(0, 5), padx=(0, 5))
    left_frame.page_sc_entry_note.insert(0, page_data_cache['select_and_change_page'][4])

    # 第9行，动态提示信息 (使用 StringVar)
    page_sc_prompt_msg_2 = tk.StringVar(root)
    page_sc_prompt_msg_2.set('请提供至少一个信息')
    # 使用 foreground 颜色让用户更容易注意到提示
    page_sc_lbl_prompt_2 = tk.Label(left_frame, textvariable=page_sc_prompt_msg_2, foreground='red')  # 因为ttk.Label在这里出现了字体无法显示问题（边框可以），将ttk.Label改为tk.Label，其颜色支持更稳定
    page_sc_lbl_prompt_2.grid(column=0, columnspan=3, row=9, sticky='ew', pady=5)

    # 第10行，'清空'和'修改'按钮
    ttk.Button(left_frame, text="清空", command=clear_entry).grid(
        column=1, row=10, padx=30, pady=10, sticky='w'
    )
    ttk.Button(left_frame, text="修改", command=change).grid(
        column=1, row=10, padx=30, pady=10, sticky='e'
    )

    # 第11行，一些提示信息
    ttk.Label(left_frame, foreground='green', text='''
注：
        1. '待修改项' 的 '号码' 是必填的，其余为选填
        2. '修改为'中没有填写的内容（如号码、姓名、时间、备注）会保持原样，不会被修改
        3. “添加时间”中年月日应该使用空格分隔，如 2026  7  9，使用斜杠分割如 2026/7/9 也可以
''', ).grid(column=0, columnspan=3, row=11, sticky='w', padx=5)




    ######## 绑定键盘事件到输入框，使它们可以通过Tab和上下箭头键切换焦点
    # 本界面的Enter键的功能和方法
    def focus_first_entry(event):    # 聚焦到第一个输入框
        left_frame.page_sc_entry_phone_num_will_changed.focus_set()    # 聚焦到第一个输入框
        return 'break'  # 显式返回'break'可以阻止tk自动跳转，如Tab默认行为是跳到下一个控件
    def focus_second_entry(event):   # 聚焦到第二个输入框
        left_frame.page_sc_entry_phone_num.focus_set()
        return 'break'

    # 第一个输入框（待修改号码）
    left_frame.page_sc_entry_phone_num_will_changed.bind('<Return>', lambda e: show_msg_of_old_phone_num())
        # 第一个输入框运行使用回车键查看信息
    left_frame.page_sc_entry_phone_num_will_changed.bind('<Tab>' , focus_second_entry)
    left_frame.page_sc_entry_phone_num_will_changed.bind('<Down>', focus_second_entry)
    # 第二个输入框（修改后号码）
    left_frame.page_sc_entry_phone_num.bind('<Up>'  , focus_first_entry)
    left_frame.page_sc_entry_phone_num.bind('<Down>', focus_next_window)
    left_frame.page_sc_entry_phone_num.bind('<Tab>' , focus_next_window)
    # 第三个输入框（修改后姓名）
    left_frame.page_sc_entry_name.bind(     '<Up>'  , focus_prev_window)
    left_frame.page_sc_entry_name.bind(     '<Down>', focus_next_window)
    left_frame.page_sc_entry_name.bind(     '<Tab>' , focus_next_window)
    # 第四个输入框（修改后添加时间）
    left_frame.page_sc_entry_add_time.bind( '<Up>'  , focus_prev_window)
    left_frame.page_sc_entry_add_time.bind( '<Down>', focus_next_window)
    left_frame.page_sc_entry_add_time.bind( '<Tab>' , focus_next_window)
    # 第四个输入框（修改后备注信息）
    left_frame.page_sc_entry_note.bind(     '<Up>'  , focus_prev_window)
    left_frame.page_sc_entry_note.bind(     '<Tab>' , focus_first_entry)




def show_all_users_page():
    '''使用列表框显示所有用户信息的界面'''
    clear_left_frame()  # 先清空左侧框架，避免多次调用导致控件重叠

    global current_left_page
    current_left_page = 'show_all'  # 修改界面标识，给界面信息缓存程序提供信息

    # 本界面使用的方法
    def refresh():
        '''刷新列表框'''
        page_show_mylist.delete(0, tk.END)  # 清空
        page_show_mylist.insert(tk.END, '______号码______|_姓名_|_注册日期_|______备注______')
        for datas in sql.get_all_users_msg():  # 获取所有用户信息，格式化后插入列表框
            page_show_mylist.insert(tk.END, f'{data_conversion.phone_num_format(datas[0])}    {datas[1]}    {datas[2]}    {datas[3]}')

    def get_selected_items_in_listbox() -> str:
        '''获取列表框中选中的项的内容'''
        selected_item = page_show_mylist.curselection()
        if selected_item:
            # 获取选中项的文本
            item_text = page_show_mylist.get(selected_item[0])
            return item_text

    def delete_item_in_listbox():
        selected_item = get_selected_items_in_listbox()  # 获取选定列表框的信息

        if not selected_item or selected_item == '______号码______|_姓名_|_注册日期_|______备注______':
            return    # 没有选择和提示信息不处理

        msg1 = f'确认要删除用户信息\n    [{selected_item}]\n吗?'
        msg2 = f'请再次确认是否删除\n    [{selected_item}]'

        if messagebox.askyesno('确认删除', msg1) and messagebox.askyesno('再次确认', msg2):
            # 仅当用户确认两次后才删除（askyesno选择yes返回True）
            logger.info('# 快捷删除信息 - [%s]', selected_item)

            try :
                sql.delete(
                        (
                        data_conversion.get_phone_number_from_entry(selected_item.split('    ')[0], allow_null=False),
                        None, None, None
                        )
                    )    # 尝试通过主键电话号码来删除信息，列表框中每个元素以4个空格分隔，
                         # 则selected_item.split('    ')[0]为电话号码
            except error.ProjectBaseException as e:    # 自定义错误，在错误前加'error.'以标记自定义错误
                messagebox.showerror('删除时错误', f'删除时出现异常\nerror.{e.__class__.__name__}: {e.__str__()}')
            except Exception as e:    # 其他错误
                messagebox.showerror('删除时错误', f'删除时出现异常\n{e.__class__.__name__}: {e.__str__()}')
            else:
                refresh()    # 删除成功后进行刷新，显示最新消息

    def update_item_in_listbox():
        '''打开'修改'界面，选中的用户信息将被加入‘修改’界面的输入框中，方便修改'''
        selected_item = get_selected_items_in_listbox()  # 获取选定列表框的信息

        if not selected_item or selected_item == '______号码______|_姓名_|_注册日期_|______备注______':
            return    # 没有选择和提示信息不处理

        # 修改缓存信息，修改‘搜索并修改’页面的‘待修改号码’为当前选定列表框中提取的号码
        # 以方便用户修改
        global page_data_cache
        page_data_cache['select_and_change_page'][0] = selected_item.split('    ')[0]

        # 切换到‘搜索并修改’页面
        select_and_change_page()

    page_show_sb = tk.Scrollbar(left_frame)
    page_show_sb.pack(side = tk.RIGHT, fill = tk.Y)

    page_show_mylist = tk.Listbox(left_frame, yscrollcommand = page_show_sb.set)

    page_show_mylist.insert(tk.END, '______号码______|_姓名_|_注册日期_|______备注______')
    for datas in sql.get_all_users_msg():  # 获取所有用户信息，格式化后插入列表框
        page_show_mylist.insert(tk.END, f'{data_conversion.phone_num_format(datas[0])}    {datas[1]}    {datas[2]}    {datas[3]}')

    page_show_mylist.pack(fill="both", expand=True)
    page_show_sb.config( command = page_show_mylist.yview )

    # side=tk.LEFT使按钮从左到右排列。fill='x', expand=True让按钮扩展以填满可用空间
    ttk.Button(left_frame, text="刷新", width=20, command=refresh ).pack(side=tk.LEFT, fill='x', expand=True)
    ttk.Button(left_frame, text="删除", width=20, command=delete_item_in_listbox).pack(side=tk.LEFT, fill='x', expand=True)
    ttk.Button(left_frame, text="修改", width=20, command=update_item_in_listbox).pack(side=tk.LEFT, fill='x', expand=True)



def main():
    create_right_page()  # 先构建右侧按钮界面
    search_page()        # 默认左侧显示搜索界面
    root.mainloop()      # 启动主循环



main()  # 导入即运行
