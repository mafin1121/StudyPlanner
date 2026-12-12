import json
import sys
from pathlib import Path

#找到與storage.pyc或是exe檔同資料夾中的tasks.json檔案位子
if getattr(sys, "frozen", False):
    BASE_DIR = Path(sys.executable).resolve().parent
else:
    BASE_DIR = Path(__file__).resolve().parent
FILE_NAME = BASE_DIR / "tasks.json"

#得到所有json中的資料
def load_all_Task() -> dict:

    try:
        with open(FILE_NAME, "r", encoding = "utf-8") as f:
            return json.load(f)

    except(FileNotFoundError, json.JSONDecodeError):
        return{}

#儲存所有資料進json
def save_all_Task(all_data: dict) -> None:

    with open(FILE_NAME, "w", encoding = "utf-8") as f:
        json.dump(all_data, f, ensure_ascii = False, indent = 2)

#獲取特定任務的資料
def load_Task(title: str) -> dict:

    all_data = load_all_Task()
    return all_data[title]

#儲存單項任務
def save_Task(title: str, task_data: dict) -> None:

    all_data = load_all_Task()
    all_data[title] = task_data
    save_all_Task(all_data)
