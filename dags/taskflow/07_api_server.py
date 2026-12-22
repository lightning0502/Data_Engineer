# 패키지 가져오기
import pendulum

from datetime import timedelta
from airflow.sdk import dag, task, get_current_context
from common.readonly import READ_ONLY
from common.sensor import json_to_csv
from airflow.providers.standard.operators.trigger_dagrun import TriggerDagRunOperator
from common.api_server import *

# DAG 정의 (데코레이터 + 함수)
@dag(
    dag_id = "07_api_server", # DAG를 구분하는 값으로 고유해야함
    description = "07_api_server -> FastAPI 연계",
    default_args = READ_ONLY.ARGS_OPTION.copy(), # 원본 딕셔너리 오염 방지용 복사본 전달
    schedule = READ_ONLY.SCHEDULE_ONCE,
    start_date = pendulum.datetime(2026, 12, 20, tz=READ_ONLY.KST),
    catchup = False, # 스케쥴러 시작일 이후 누락된 Task들을 자동 소급 처리 여부 설정
    tags = ["API", "Server", "FastAPI"]
)

def api_server():
    # 고객 테이블 더미 데이터 생성
    @task(task_id="task_init_table_insert_user")
    def task_init_table_insert_user():
        api_init()
        pass

    @task(task_id="task_extract_user")
    def task_extract_user():
        return api_extract()

    @task(task_id="task_transform_user")
    def task_transform_user( _user_data ):
        return api_transform( _user_data )

    @task(task_id="task_load_user")
    def task_load_user( _result ):
        api_load( _result )

    # 정의
    user_data = task_extract_user()
    task_load_user( task_transform_user( user_data ))

    # 의존성
    task_init_table_insert_user() >> user_data

# 함수 호출 (@dag 데코가 연결된 객체를 호출함으로써 DAG 객체가 생성됨)
api_server()