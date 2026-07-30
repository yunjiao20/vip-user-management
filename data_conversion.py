'''
data_conversion.py

用于保存数据转换和处理的方法
'''
import time

import error


def get_phone_number_from_entry(phone_num_str: str, allow_null: bool) -> int|None:
    '''用于从字符串中获取电话号码。字符串中的空格和横杠将全被忽略，然后尝试返回
    一个整型。如无法转为整型，将报错error.PhoneNumberFormatError
    处理从输入框中获取的电话号码
        get_phone_number('13471293119', True) == 13471293119
        get_phone_number('134-7129-3119', True) == 13471293119
        get_phone_number('134  7 129 3119   ', True) == 13471293119

        get_phone_number('', True) is None
        get_phone_number('', False)    # error.NullPhoneNumber: 电话号码不能为空
    allow_null 标志是否允许空值，如不允许，当处理结果为空值时将会报错。当添加用户
    时，allow_null 应为Flase以不允许空值。当查询用户时，应当允许空值
    '''
    phone_num_str = phone_num_str.replace(' ', '').replace('-', '')  # 忽略空格和'-'

    if (not phone_num_str) and (not allow_null):    # 如果电话号码为空且不允许空值（添加数据）
        raise error.NullPhoneNumber(f'电话号码不能为空')
    elif (not phone_num_str) and (allow_null):    # 电话号码为空且允许空值
        return None

    try:
        phone_num = int(phone_num_str)
    except ValueError:
        raise error.PhoneNumberFormatError(f'电话号码{phone_num_str}包含非法字符，电话号码中只能插入空格和"-"')

    if len(phone_num_str) != 11:
        raise error.PhoneNumberFormatError(f'电话号码的位数必须是11位')
    if phone_num_str[0] != '1':
        raise error.PhoneNumberFormatError(f'中国大陆地区11位电话号码的第一位数字必须是1')

    return phone_num

def phone_num_format(phone_num: int) -> str|None:
    '''将11位数字形式的电话号码改为易于阅读的字符串，用于列表框显示
    如：phone_num_format(15922349230) == '159 2234 9230' '''
    phone_num_format_str = str(phone_num)

    if len(phone_num_format_str) != 11:
        raise error.Debug(f'[Debug form data_conversion.phone_num_format]: 提供的电话号码"{phone_num}"不是11位数字')

    return f'{phone_num_format_str[:3]} {phone_num_format_str[3:7]} {phone_num_format_str[7:]}'

def get_name_from_entry(name_in_entry: str, allow_null: bool) -> str|None:
    '''处理从输入框中获取的姓名————忽略其中所有的空格
    allow_null == Flase时，不允许空用户名，将报错error.NullUserName

    当插入数据时，allow_null应为Flase（用户名不允许为空）
    查询数据时，应为True（查询数据时只用提供至少一个信息）
    '''
    name = name_in_entry.replace(' ', '')

    if (not name) and (not allow_null):  # 当用户名为空且不允许空值时
        raise error.NullUserName(f'用户名不能为空')
    elif (not name.replace(' ', '')) and (allow_null):    # 用户名为空且允许空值
        return None

    return name

def get_time_from_entry(time_str: str) -> str|None:
    '''从输入框获取的字符串中获取格式化的时间以便sql查询，如：
           get_time_from_entry('2026 7  6') == '2026/7/6'
           get_time_from_entry('20 2  5/1 1  /3') == '2025/11/3'
       传入的年月日必须按照空格分隔，对用户要这么说，因为空格便于用户输入
       不过，当'/'的数量正好为2时，年月日会使用'/'来分隔，其中的空格全部忽略
       因为此功能在搜索和添加数据时都是可选项，提供空值时不会报错
       '''

    # 当时间字符串中存在2个'/'时，忽略空格使用'/'分隔。否则使用空格分隔
    year_month_date_list = time_str.replace(' ', '').split('/') if time_str.count('/') == 2 \
                                                                else time_str.split()

    if not year_month_date_list:  # 列表中没有元素，空值
        return None
    elif len(year_month_date_list) != 3:    # 日期必须显式包含年月日
        raise error.DateFormatError('日期格式错误，应使用如  2026  7  6  的格式提供信息，年月日以空格分隔')
    elif len(year_month_date_list[0]) != 4:   # 年份必须有4位
        raise error.DateFormatError('日期格式错误，年份应该为4位数数字')

    try:    # 检查是否每个元素都是数字
        [int(i) for i in year_month_date_list]
    except ValueError:
        raise error.DateFormatError('日期中不能包含非数字字符')

    return f'{year_month_date_list[0]}/{year_month_date_list[1]}/{year_month_date_list[2]}'

def get_note_from_entry(note: str) -> str|None:
    '''对输入框中获取的备注信息进行处理，删掉信息左右的空格，只有空格返回None'''
    if not note.replace(' ', ''):    # 只有空格则返回None
        return None
    return note.strip()

def get_format_time() -> str:
    '''获取当前的格式化时间，如
           get_format_time() == '2026/7/6'
    '''
    current_time_struct = time.localtime()  # 当前时间的结构化元组，可以使用.tm_year访问，
                                            # 也可以使用[0]、[1]访问
    return f'{current_time_struct.tm_year}/{current_time_struct.tm_mon}/{current_time_struct.tm_mday}'

def current_time() -> str:
    '''获取详细的当前格式化时间，年/月/日/时:分:秒，如2026/7/23/12:41:52'''
    now = time.localtime()
    return f'{now.tm_year}/{now.tm_mon}/{now.tm_mday}/{now.tm_hour}:{now.tm_min}:{now.tm_sec}'

def pop_up_user_datas_list(
    datas: list[ tuple[int, str, str|None, str|None] ],
    max_show: int = 3
) -> str:
    '''
    弹窗中的空间是有限的，这个函数通过限制显示的用户信息的行数来避免显示过多，
    此函数专用于处理弹窗中待显示的sql信息，返回一个字符串，如数据大于max_show（默认为3）时

    '\n123 4567 8900    李白    2026/7/9    None\n256 7825 9712    小白    2026/7/9    有点骨感\n392 2823 7833    小明    2026/7/10    None\n...\n'

    否则
    '''
    if not datas:
        raise error.Debug(f'[Debug from data_conversion.pop_up_user_datas_list]: 传入的数据datas为{datas}，这不应该是为空')

    if len(datas) <= max_show:    # 显示数据小于最大显示数据的，没有'...'
        ret_str = ''
        for data in datas:
            ret_str += f'\n[{phone_num_format(data[0])}    {data[1]}    {data[2]}    {data[3]}]'

        return ret_str + '\n'  # 字符串末尾也要加一个换行

    else :    # 待显示的数据超过了max_show，显示前max_show行，添加一个'...'
        ret_str = ''
        for i in range(max_show):    # 只显示前max_show行
            ret_str += f'\n[{phone_num_format(datas[i][0])}    {datas[i][1]}    {datas[i][2]}    {datas[i][3]}]'

        return ret_str + '\n...\n'
