# 패키지 가져오기
import random
import pendulum

from datetime import timedelta
from airflow.sdk import dag, task, get_current_context
from common.readonly import READ_ONLY
from common.sensor import extract_rows, transform_rows, load_rows, CREATE_SENSOR_TABLE

# SQL 관련 오퍼레이터 획득
from airflow.providers.common.sql.operators.sql import SQLExecuteQueryOperator

# TASK 구성은 하이브리드(Taskflow + Operator)
# MySQL은 RDB를 활용 + ETL 구성
# TASK : create_table -> 더미 데이터 insert -> extract -> transform -> load
# Data : 오픈 센서 데이터 3건을 화/섭씨 데이터로 서로 컨버전 처리 + Xcom 연계


# DAG 정의 (데코레이터 + 함수)
@dag(
        dag_id = "05_mysql_etl", # DAG를 구분하는 값으로 고유해야함
        description = "05_mysql_etl",
        default_args = READ_ONLY.ARGS_OPTION.copy(), # 원본 딕셔너리 오염 방지용 복사본 전달
        schedule = READ_ONLY.SCHEDULE_ONCE,
        start_date = pendulum.datetime(2026, 12, 20, tz=READ_ONLY.TIME_ZONE_SEOUL),
        catchup = False, # 스케쥴러 시작일 이후 누락된 Task들을 자동 소급 처리 여부 설정
        tags = ["MySQL", "ETL"]
)

def mysql_etl():
    # 정의
    create_db_table = SQLExecuteQueryOperator(
        task_id = "create_table_task",
        conn_id = "mysql_default",
        sql     = CREATE_SENSOR_TABLE
    )

    @task(task_id="extract")
    def extract():
        return extract_rows(get_current_context())
    
    @task(task_id="transform")

    def transform( rows ):
        # 획득한 데이터를 변환처리(전처리)->화씨데이터구성
        return transform_rows( rows )
    
    @task(task_id="load")
    def load( rows ):
        load_rows( rows )
    
    # 할당
    raw_data = extract()
    processed = transform( raw_data ) # 인자값으로 넘길 경우 Xcom 사용을 의미 (3.X version)
    load( processed )

    # 의존성
    create_db_table >> raw_data

    pass


# 함수 호출 (@dag 데코가 연결된 객체를 호출함으로써 DAG 객체가 생성됨)
mysql_etl()