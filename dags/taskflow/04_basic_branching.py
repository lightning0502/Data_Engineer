# 패키지 가져오기
from datetime import timedelta
import random
from airflow.sdk import dag, task, TriggerRule # 분기 사용

# 업무를 진행하지 않는 operator 지정! 시작, 분기, 합류, 그래프 구조 등 표현식 구성 시 사용
from airflow.providers.standard.operators.empty import EmptyOperator

import pendulum
from common.readonly import READ_ONLY

# DAG 정의 (데코레이터 + 함수)
@dag(
        dag_id = "04_basic_branching", # DAG를 구분하는 값으로 고유해야함
        description = "04_basic_branching + TriggerRule",
        default_args = READ_ONLY.ARGS_OPTION.copy(), # 원본 딕셔너리 오염 방지용 복사본 전달
        schedule = READ_ONLY.SCHEDULE_ONCE,
        start_date = pendulum.datetime(2026, 12, 20, tz=READ_ONLY.TIME_ZONE_SEOUL),
        catchup = False, # 스케쥴러 시작일 이후 누락된 Task들을 자동 소급 처리 여부 설정
        tags = ["basic", "branching", "TriggerRule"]
)

def basic_branching():
    # 정의
    @task.branch(task_id="choice_branch")
    def choice_branch():
        return random.choice(["run_process", "skip"]) # 변수명이 아닌 실제 task_id를 선택

    @task()
    def run_process():
        print("Process Task Run!")

    # 생성
    start = EmptyOperator(task_id="start")
    skip = EmptyOperator(task_id="skip")
    end = EmptyOperator(
        task_id="end",

        # 상위 TASK 중 실패는 없음 + 성공이 최소 한 개 이상일 때
        trigger_rule = TriggerRule.NONE_FAILED_MIN_ONE_SUCCESS
    )
    branch = choice_branch()

    # 하나의 함수에 여러 ID를 할당하는 방법
    process = run_process.override(task_id="run_process")()

    # 의존성
    start >> branch >> [process, skip] >> end

    pass


# 함수 호출 (@dag 데코가 연결된 객체를 호출함으로써 DAG 객체가 생성됨)
basic_branching()