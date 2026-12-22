# 패키지 가져오기
import pendulum

from datetime import timedelta
from airflow.sdk import dag, task, get_current_context
from common.readonly import READ_ONLY

# SQL 관련 오퍼레이터 획득
from airflow.providers.common.sql.operators.sql import SQLExecuteQueryOperator

# DAG 정의 (데코레이터 + 함수)
@dag(
        dag_id = "06_multi_dag_load", # DAG를 구분하는 값으로 고유해야함
        description = "06_multi_dag_load",
        default_args = READ_ONLY.ARGS_OPTION.copy(), # 원본 딕셔너리 오염 방지용 복사본 전달
        schedule = READ_ONLY.SCHEDULE_ONCE,
        start_date = pendulum.datetime(2026, 12, 20, tz=READ_ONLY.KST),
        catchup = False, # 스케쥴러 시작일 이후 누락된 Task들을 자동 소급 처리 여부 설정
        tags = ["multi", "ETL", "load"]
)

def multi_dag_load():
    def _load( context ):
        pass

    pass


# 함수 호출 (@dag 데코가 연결된 객체를 호출함으로써 DAG 객체가 생성됨)
multi_dag_load()