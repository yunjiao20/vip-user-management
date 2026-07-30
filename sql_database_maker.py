'''
用于制作含有特定表结构的sqlite数据库文件
'''
import sqlite3




def make(db_path: str):
    conn = conn = sqlite3.connect(db_path)
    cur  = conn.cursor()

    cur.execute('create table vip_users (                                  \
                                         phone_number INTEGER PRIMARY KEY, \
                                         vip_user_name TEXT NOT NULL,      \
                                         add_time TEXT,                    \
                                         note TEXT                         \
                                        )'
                )

    conn.commit()  # 没有这个会不会更改
    cur.close()
    conn.close()
