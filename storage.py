import json
import sys
from pathlib import Path

#找到與storage.pyc或是exe檔同資料夾中的tasks.json檔案位子
if getattr(sys, "frozen", False):
    BASE_DIR = Path(sys.executable).resolve().parent
else:
    BASE_DIR = Path(__file__).resolve().parent
FILE_NAME = BASE_DIR / "tasks.json" #標定檔案位子

#得到所有json中的資料
def load_all_Task() -> dict:

    try:
        with open(FILE_NAME, "r", encoding = "utf-8") as f:
            return json.load(f) #載入

    except(FileNotFoundError, json.JSONDecodeError): #若沒有.json檔創造空字典
        return{}

#儲存所有資料進json
def save_all_Task(all_data: dict) -> None:

    with open(FILE_NAME, "w", encoding = "utf-8") as f:
        json.dump(all_data, f, ensure_ascii = False, indent = 2) #寫入

#獲取特定任務的資料
def load_Task(title: str) -> dict:

    all_data = load_all_Task() #載入所有任務
    return all_data[title] #只回傳單項任務資料

#儲存單項任務
def save_Task(title: str, task_data: dict) -> None:

    all_data = load_all_Task() #載入所有任務
    all_data[title] = task_data #新增鑰匙與資料
    save_all_Task(all_data) #儲存所有資料
