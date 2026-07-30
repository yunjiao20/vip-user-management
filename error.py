'''
error.py

自定义错误
包含自定义错误基类ProjectBaseException

Exception
    └- ProjectBaseException
           |- Debug
           |- ConfigFileError
           |- PortIsOccupied
           |- SQLError
           |    |- SQLTimeOut
           |    └- DatabaseFileNotFound
           |- GuiError
           |- DataError
           |    |- PhoneNumberFormatError
           |    |- NullPhoneNumber
           |    |- NullUserName
           |    └- DateFormatError
           |- BackupError
           └- Tip
'''



class ProjectBaseException(Exception):
    '''自定义异常基类'''
    def __init__(self, message):
        super().__init__(message)



class Debug(ProjectBaseException):
    '''用于报告一些不应该出现的错误，以便调试'''
    def __init__(self, message):    super().__init__(message)

class ConfigFileError(ProjectBaseException):
    '''配置文件出现错误，如配置文件不存在、配置信息格式非法（一行出现多个'='、需要数字的信息
    使用字符串、需要整型提供字符串等）等'''
    def __init__(self, message):    super().__init__(message)

class PortIsOccupied(ProjectBaseException):
    '''用于标志端口正在被使用'''
    def __init__(self, message):    super().__init__(message)


class SQLError(ProjectBaseException):
    '''SQL相关错误的父类'''
    def __init__(self, message):    super().__init__(message)
class DatabaseFileNotFound(SQLError):
    '''SQLite数据库文件不存在'''
    def __init__(self, message):    super().__init__(message)
class SQLTimeOut(SQLError):
    '''SQLite连接超时'''
    def __init__(self, message):    super().__init__(message)


class DataError(ProjectBaseException):
    '''用户传入非法数据'''
    def __init__(self, message):    super().__init__(message)
class PhoneNumberFormatError(DataError):
    '''提供的电话号码格式有误：经删掉空格和'-'后不能转化成整型'''
    def __init__(self, message):    super().__init__(message)
class NullPhoneNumber(DataError):
    '''添加用户时，提供的电话号码不能为空'''
    def __init__(self, message):    super().__init__(message)
class NullUserName(DataError):
    '''添加用户时，提供的用户姓名不能为空'''
    def __init__(self, message):    super().__init__(message)
class DateFormatError(DataError):
    '''提供的日期格式错误'''
    def __init__(self, message):    super().__init__(message)

class BackupError(ProjectBaseException):
    '''备份时错误'''
    def __init__(self, message):    super().__init__(message)

class Tip(ProjectBaseException):
    '''用于封装一些小提示，因为一些情况gui界面中会有一些不算错误的提示信息，它们也用异常传递'''
    def __init__(self, message):    super().__init__(message)
