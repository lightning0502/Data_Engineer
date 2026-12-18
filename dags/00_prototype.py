# 패키지 가져오기
from airflow.sdk import dag, task
import pendulum

# DAG 정의 (Directed Acyclic Graph)
@dag(
    dag_id = "prototype_댁",

    # 1월 1일로 입력하면 오늘 12월 18일까지 누락된 부분을 체크하게 됨. 
    start_date = pendulum.datetime(2026, 12, 15, tz="Asia/Seoul"),

    # 스케쥴이 없으므로 강제로 트리거를 부여해야함
    schedule = "@Daily", # None

    tags = ["택댁", "잉"]    
)

# Task 구성 (02버전(복잡함), 03버전(개선된))
def hello_task():
    @task # 함수 위에 붙이면 task로 설정됨
    def task_hello():
        print("HELLO WORLD!")

    task_hello()

# Task Run
hello_task()