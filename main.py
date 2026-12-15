import tkinter as tk
from tkinter import ttk
import sv_ttk
import logic
from tkcalendar import DateEntry
from datetime import date, timedelta

editing_title: str | None = None #使用semaphore避免競爭不可共用資源deadlock

#顯示編輯區
def show_edit(title):

    global editing_title
    editing_title = title #設定semaphore
    for widget in bottom_frame.winfo_children(): #刪除原本編輯區
    
        widget.destroy()
    #frames
    edit_button_frame = ttk.Frame(bottom_frame)

    edit_button_frame.grid(row = 3, column = 3, padx = 8, pady = 8, sticky = "e")
    
    #labels
    edit_title_label = ttk.Label(bottom_frame, text = f"正在編輯: {title} (編輯時請勿刪除此任務)", font = default_font)
    edit_subject_label = ttk.Label(bottom_frame, text = "科目:", font = default_font)
    edit_Dday_label = ttk.Label(bottom_frame, text = "截止日期:", font = default_font)
    edit_esti_label = ttk.Label(bottom_frame, text = "預估時長:", font = default_font)
    edit_priority_label = ttk.Label(bottom_frame, text = "優先級:", font = default_font)
    bot_error_label = ttk.Label(bottom_frame, text = "")

    edit_title_label.grid(row = 0, column = 0,columnspan = 4, padx = 8, pady = 8, sticky = "ew")
    edit_subject_label.grid(row = 1, column = 0, padx = 8, pady = 8, sticky = "ew")
    edit_Dday_label.grid(row = 1, column = 2, padx = 8, pady = 8, sticky = "ew")
    edit_esti_label.grid(row = 2, column = 0, padx = 8, pady = 8, sticky = "ew")
    edit_priority_label.grid(row = 2, column = 2, padx = 8, pady = 8, sticky = "ew")
    bot_error_label.grid(row = 3, column = 0, columnspan = 3, padx = 8, pady= 8, sticky = "w")

    #entries
    edit_subject_entry = ttk.Entry(bottom_frame, width = entry_width)
    edit_Dday_entry = DateEntry(
        bottom_frame,
        width = entry_width,
        font = ("Microsoft JhengHei", 11),
        date_pattern = "yyyy-mm-dd",
        state = "readonly" #只能從月曆選擇無法自行輸入避免回傳值錯誤
        )
    edit_esti_entry = ttk.Entry(bottom_frame, width = entry_width)
    edit_priority_combobox = ttk.Combobox(bottom_frame, values = ["低", "中", "高"], state = "readonly", font = default_font, width = entry_width)

    edit_subject_entry.insert(0, logic.check_e(title, "subject"))
    edit_Dday_entry.set_date(date.today() + timedelta(days = int(logic.check_e(title, "Dday"))))
    edit_esti_entry.insert(0, logic.check_e(title, "esti_hours"))
    edit_priority_combobox.set(logic.check_e(title, "priority"))

    edit_subject_entry.grid(row = 1, column = 1, padx = 8, pady = 8, sticky = "ew")
    edit_Dday_entry.grid(row = 1, column = 3, padx = 8, pady = 8, sticky = "ew")
    edit_esti_entry.grid(row = 2, column = 1, padx = 8, pady = 8, sticky = "ew")
    edit_priority_combobox.grid(row = 2, column = 3, padx = 8, pady = 8, sticky = "ew")

    #buttons
    def edit(title) -> None:

        global editing_title
        #獲取輸入資訊
        subject = edit_subject_entry.get().strip()
        Dday = logic.count_days(edit_Dday_entry.get_date())
        esti_hours = edit_esti_entry.get().strip()
        priority = edit_priority_combobox.get()
        if not(not subject or not esti_hours or int(Dday) <= 0 or not logic.is_validHours(esti_hours)): #防呆
            #編輯字典
            logic.config_e(title, "subject", subject)
            logic.config_e(title, "Dday", Dday)
            logic.config_e(title, "esti_hours", esti_hours)
            logic.config_e(title, "priority", priority)
            editing_title = None #關閉semaphore
            for widget in bottom_frame.winfo_children(): #刪除編輯區
                
                widget.destroy()
            show_sorted_tasks() #重新排序
        else: #錯誤訊息
            bot_error_label.configure(text = "輸入格式錯誤或是截止日期已超過 請檢察輸入後重新嘗試", font = ("Microsoft JhengHei", 12), foreground = "#bb2828")

    #取消按鈕功能
    def cancel() -> None:

        global editing_title
        for widget in bottom_frame.winfo_children(): #刪除編輯區
                        
            widget.destroy()
        editing_title = None #關閉semaphore

    done_button = ttk.Button(edit_button_frame, text = "完成", style = "Default.TButton", command = lambda: edit(title))
    cancel_button = ttk.Button(edit_button_frame, text = "取消", style = "Default.TButton", command = cancel)

    cancel_button.pack(side = "left", padx = (0, 8))
    done_button.pack(side = "left")
    
#刪除按鈕功能
def delete(title: str) -> None:

    if title == editing_title: #如果semaphore指示開啟 拒絕存取

        return
    else:
        logic.remove_Task(title) #在資料庫移除該任務
        show_sorted_tasks() #重新排序

#顯示排列後的待辦
def show_sorted_tasks() -> None:

    sequence = logic.sort_tasks() #排列任務
    for widget in cards_frame.winfo_children(): #刪除原本待辦列

         widget.destroy()
    for i, title in enumerate(sequence): #創造任務卡片

        cardfont = ("Microsoft JhengHei", 13, "bold")

        #frame
        card = ttk.LabelFrame(cards_frame, text = title, padding = 16, width = 500)
        button_frame = ttk.Frame(card)
        card.grid(row = i + 1, column = 0, padx = 8, pady = 8, sticky = "nsew")
        button_frame.grid(row = 0, column = 1, padx = (4, 0), pady = 0, sticky = "ne")

        #label
        card_subject_label = ttk.Label(card, text = f"科目: {logic.check_e(title, 'subject')}", font = cardfont)
        card_Dday_label = ttk.Label(card, text = f"截止日期: {logic.check_e(title, 'Dday')} 天", font = cardfont)
        card_estihours_label = ttk.Label(card, text = f"預估時長: {logic.check_e(title, 'esti_hours')} 小時", font = cardfont)
        card_subject_label.grid(row = 0, column = 0, padx = 8, pady = 8, sticky = "w")
        card_Dday_label.grid(row = 1, column = 0, padx = 8, pady = 8)
        card_estihours_label.grid(row = 1, column = 1, padx = 8, pady = 8)

        #button
        edit_button = ttk.Button(button_frame, text = "✎",style = "Small.TButton", command = lambda t = title: show_edit(t))
        delete_button = ttk.Button(button_frame, text = "✕",style = "Small.TButton", command = lambda t = title: delete(t))

        edit_button.grid(row = 0, column = 0, padx = 2)
        delete_button.grid(row = 0, column = 1, padx = 2)

        #checkbox
        #打勾時更新資料庫
        def on_check(title: str, var: tk.BooleanVar) -> None:

            value = bool(var.get()) #獲取打勾狀態
            var.set(value)
            logic.config_e(title, "completed", value) #修改資料庫
        
        checkvar = tk.BooleanVar(value = False)
        checkbox = ttk.Checkbutton(button_frame, variable = checkvar, command = lambda t = title, v = checkvar: on_check(t, v))
        checkbox.state(["!alternate"]) #避免"-"狀態

        checkbox.grid(row = 0, column = 2, padx = 2)

        #configuration
        card.columnconfigure(1, weight = 1)

#獲取輸入任務資料
def get_task_entry() -> None:

    #獲取輸入資訊
    title = title_entry.get().strip()
    subject = subject_entry.get().strip()
    Dday = logic.count_days(Dday_entry.get_date())
    esti_hours = esti_hours_entry.get().strip()
    prior = prior_combobox.get()
    if not(not title or not subject or not esti_hours or int(Dday) <= 0 or not logic.is_validHours(esti_hours)): #防呆
        logic.add_Task(title, subject, Dday, esti_hours, prior) #於資料庫加入任務
        show_sorted_tasks() #重新排序
        #初始化
        title_entry.delete(0, "end")
        subject_entry.delete(0, "end")
        Dday_entry.set_date(date.today())
        esti_hours_entry.delete(0, "end")
        prior_combobox.set("中")
        top_error_label.configure(text = "")
    else: #錯誤訊息
        top_error_label.configure(text = "輸入格式錯誤或是截止日期已超過 請檢察輸入後重新嘗試", font = ("Microsoft JhengHei", 12), foreground = "#bb2828")

#讓待辦區隨加入卡片伸長/縮短
def on_cards_configure(event):

    canva.configure(scrollregion = canva.bbox("all"))

#滑鼠捲動
def on_mousescroll(event):

    top, bottom = canva.yview() #得到上限下限
    steps = int(-1 * (event.delta / 120)) #設定滑鼠捲動量
    if steps < 0 and top <= 0.0: #檢查是否已達頂部
        return
    if steps > 0 and bottom >= 1.0: #檢查是否已達底部
        return
    canva.yview_scroll(steps, "units") #執行捲動

#window settings
window = tk.Tk()
sv_ttk.set_theme("dark") #使用sv_ttk的dark主題
window.geometry("1280x720")
window.title("study planner")

default_font = ("Microsoft JhengHei", 15, "bold")
entry_width = 18
style = ttk.Style()

#frames
side_frame = ttk.Labelframe(window, text = "待辦事項", padding = 16, width = 500)
top_frame = ttk.Labelframe(window, text = "新增項目", padding = 16)
bottom_frame = ttk.Labelframe(window, text = "編輯區", padding = 16)

side_frame.grid(row = 0, rowspan = 2, column = 0, padx = (16, 8), pady = 16, sticky = "nsew")
top_frame.grid(row = 0, column = 1, padx = (8, 16), pady = (16, 8), sticky = "nsew")
bottom_frame.grid(row = 1, column = 1, padx = (8, 16), pady = (8, 16), sticky = "nsew")

side_frame.rowconfigure(0, weight = 1)
side_frame.columnconfigure(0, weight = 1)

#card canva
canva = tk.Canvas(side_frame, highlightthickness = 0)
scrollbar = tk.Scrollbar(side_frame, orient = "vertical", command = canva.yview)
cards_frame = ttk.Frame(canva)

canva.configure(yscrollcommand = scrollbar.set)
canva.grid(row = 0, column = 0, sticky = "nsew")
scrollbar.grid(row = 0, column = 2, sticky = "ns")

canva_window = canva.create_window((0, 0), window = cards_frame, anchor = "nw")
cards_frame.bind("<Configure>", on_cards_configure) #綁定event發生時執行指令
canva.bind_all("<MouseWheel>", on_mousescroll)

cards_frame.columnconfigure(0, weight = 1)

#labels
title_label = ttk.Label(top_frame, text = "標題:", font = default_font)
subject_label = ttk.Label(top_frame, text = "科目:", font = default_font)
Dday_label = ttk.Label(top_frame, text = "截止日期:", font = default_font)
esti_hours_label = ttk.Label(top_frame, text = "預估時長:", font = default_font)
prior_label = ttk.Label(top_frame, text = "優先級:", font = default_font)
top_error_label = ttk.Label(top_frame, text = "")

title_label.grid(row = 0, column = 0, padx = 8, pady = 8, sticky = "ew")
subject_label.grid(row = 1, column = 0, padx = 8, pady = 8, sticky = "ew")
Dday_label.grid(row = 1, column = 2, padx = 8, pady = 8, sticky = "ew")
esti_hours_label.grid(row = 2, column = 0, padx = 8, pady = 8, sticky = "ew")
prior_label.grid(row = 2, column = 2, padx = 8, pady = 8, sticky = "ew")
top_error_label.grid(row = 3, column = 1, columnspan = 3, padx = 8, pady = 8, sticky = "w")

#entries/combobox
title_entry = ttk.Entry(top_frame, width = entry_width)
subject_entry = ttk.Entry(top_frame, width = entry_width)
Dday_entry = DateEntry(
    top_frame,
    width = entry_width,
    font = ("Microsoft JhengHei", 11),
    date_pattern = "yyyy-mm-dd",
    state = "readonly" #只能從月曆選擇無法自行輸入避免回傳值錯誤
    )
esti_hours_entry = ttk.Entry(top_frame, width = entry_width)
prior_combobox = ttk.Combobox(top_frame, values = ["低", "中", "高"], state = "readonly", font = default_font, width = entry_width)
prior_combobox.set("中") #預設value為"中"

title_entry.grid(row = 0, column = 1, padx = 8, pady = 8, sticky = "ew")
subject_entry.grid(row = 1, column = 1, padx = 8, pady = 8, sticky = "ew")
Dday_entry.grid(row = 1, column = 3, padx = 8, pady = 8, sticky = "ew")
esti_hours_entry.grid(row = 2, column = 1, padx = 8, pady = 8, sticky = "ew")
prior_combobox.grid(row = 2, column = 3, padx = 8, pady = 8, sticky = "ew")

#buttons
add_button = ttk.Button(top_frame, text = "新增",style = "Default.TButton", command = get_task_entry)
refresh_button = ttk.Button(side_frame, text = "↺",style = "Small.TButton", command = show_sorted_tasks)

add_button.grid(row = 3, column = 3, padx = 8, pady = 8, sticky = "e")
refresh_button.grid(row = 0, column = 1, padx = 8, pady = 8, sticky = "ne")

#configuration
window.columnconfigure(0, weight = 0)
window.columnconfigure(1, weight = 1)
window.rowconfigure(0, weight = 1)
window.rowconfigure(1, weight = 1)
style.configure("Small.TButton", font = ("Microsoft JhengHei", 8), padding = (4, 2))
style.configure("Default.TButton", font = default_font, padding = (4, 2))
style.configure("TLabelframe.Label", font = ("Microsoft JhengHei", 18, "bold"))

show_sorted_tasks() #呼叫上次關閉時的資料

window.mainloop()
