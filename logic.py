import storage
from datetime import date
import math

#新增任務
def add_Task(title: str, subject: str, Dday: int, esti_hours: int, priority: int) -> None:

    title = make_unique_title(title) #避免標題重複
    task_data = {
        "subject": subject,
        "Dday": Dday,
        "esti_hours": esti_hours,
        "priority": priority,
        "completed": False
    }
    storage.save_Task(title, task_data) #儲存進資料庫

#刪除任務
def remove_Task(title: str) -> None:

    all_tasks = storage.load_all_Task() #得到所有任務資料
    del all_tasks[title] #以標題刪除特定任務
    storage.save_all_Task(all_tasks) #儲存

#唯一標題演算法
def make_unique_title(title: str) -> str:

    remove_completed()
    all_title = storage.load_all_Task() #獲取所有標題
    if title not in all_title: #偵測標題尚未存在
        return title
    else:
        counter = 2 #如果已存在先從第二份開始計算
        candidate = f"{title}({counter})"
        while candidate in all_title: #如果還是相同括號數字再+1
            candidate = f"{title}({counter})"
            counter += 1
        return candidate

#得到任務的一項資料
def check_e(title: str, element: str):

    Task = storage.load_Task(title) #得到單項任務資料
    return Task[element] #回傳字典中指定資料

#更改任務資料
def config_e(title:str, target_e: str, data) -> None:

    Task = storage.load_Task(title) #得到單項任務資料
    Task[target_e] = data #更改資料
    storage.save_Task(title, Task) #儲存

#翻譯低中高成可計算的數字
def prior_translate(chinese: str) -> int:

    if chinese == "低":
        return 1
    if chinese == "中":
        return 2
    if chinese == "高":
        return 3

#排列順序演算法
def sort_tasks() -> list:

    remove_completed() #刪除已完成的任務
    all_title = [] #創造清單儲存所有未完成的任務標題
    tasks = storage.load_all_Task() #載入所有資料
    for title in tasks: #在清單加入所有任務標題

        all_title.append(title)
    urgent = [] #緊急任務清單
    remaining = [] #非緊急任務清單
    for title in all_title: #逐一檢查剩餘天數是否為一天

        if int(check_e(title, "Dday")) == 1:
            urgent.append(title) #若明天即將到期 加入緊急任務清單
        else:
            remaining.append(title)
    #熟悉的bubble sort最對味
    for i in range(len(remaining) - 1): #按照優先順序整理非緊急清單

        swapped = False
        for k in range(len(remaining) - 1 - i):

            if prior_translate(check_e(remaining[k], "priority")) < prior_translate(check_e(remaining[k + 1], "priority")):
                temp = remaining[k]
                remaining[k] = remaining[k + 1]
                remaining[k + 1] = temp
                swapped = True
        if not swapped:
                break
    for i in range(len(urgent) - 1): #按照優先順序整理緊急清單
    
        swapped = False
        for k in range(len(urgent) - 1 - i):

            if prior_translate(check_e(urgent[k], "priority")) < prior_translate(check_e(urgent[k + 1], "priority")):
                temp = urgent[k]
                urgent[k] = urgent[k + 1]
                urgent[k + 1] = temp
                swapped = True
        if not swapped:
                break
        
    return urgent + remaining #回傳緊急任務在前的標題清單

#計算剩餘天數
def count_days(due) -> int:

    today = date.today() #獲取今天日期
    Dday = (due - today).days #用輸入值計算剩餘天數
    return Dday

#刪除已完成的任務
def remove_completed() -> None:

    all_tasks = storage.load_all_Task() #載入所有資料
    completed = [] #創造已完成的任務清單
    for title in all_tasks: #逐一檢查是否完成
        
        if check_e(title, "completed") == True:
            completed.append(title) #若已完成 加入已完成清單
        else:
            continue
    for title in completed: #逐一刪除已完成的任務

        remove_Task(title)

#檢查是否為合規的estimate_hours輸入 要>0且為數字
def is_validHours(esti: str) -> bool:

    #使用float檢查 若為數字則可以被轉換 反之產生ValueError並回傳False
    try:
        value = float(esti)
    except ValueError:
        return False
    if math.isnan(value) or math.isinf(value) or value <= 0: #檢查轉換後是否為數字且為正數 與是否不為無限
        return False

    return True #通過檢查回傳True
