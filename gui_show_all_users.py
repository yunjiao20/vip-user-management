import tkinter as tk
from tkinter import ttk

# 创建主窗口
root = tk.Tk()
root.title("PanedWindow示例")
root.geometry('800x500')

# 创建PanedWindow控件
pane = ttk.PanedWindow(root, orient=tk.HORIZONTAL)  # 水平分割
pane.pack(fill=tk.BOTH, expand=True)  # 使用fill和expand使PanedWindow充满整个窗口

# 创建两个框架并添加到PanedWindow中
frame1 = ttk.Frame(pane)
frame2 = ttk.Frame(pane)
pane.add(frame1, weight=10)  # weight是按比例分配，这里宽度frame1:frame2 = 10:1
pane.add(frame2, weight=1)

# 在框架中添加内容
sb = tk.Scrollbar(frame1)
sb.pack(side = tk.RIGHT, fill = tk.Y)

mylist = tk.Listbox(frame1, yscrollcommand = sb.set)

mylist.insert(tk.END, ' 标识 | 数字')
for line in range(30):
    mylist.insert(tk.END, "Number " + str(line))

mylist.pack(fill="both", expand=True)
sb.config( command = mylist.yview )

ttk.Button(frame1, text="刷新", width=20).pack(side=tk.LEFT,  padx=80)
ttk.Button(frame1, text="修改", width=20).pack(side=tk.RIGHT, padx=80)


ttk.Button(frame2, text="右侧按钮1").pack(pady=0)
ttk.Button(frame2, text="右侧按钮2").pack(pady=0)
ttk.Button(frame2, text="右侧按钮3").pack(pady=0)
ttk.Button(frame2, text="右侧按钮4").pack(pady=0)
ttk.Button(frame2, text="右侧按钮5").pack(pady=0)
# 运行主循环
root.mainloop()
