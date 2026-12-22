# 패키지 가져오기
import pendulum

from datetime import timedelta
from airflow.sdk import dag, task, get_current_context
from common.readonly import READ_ONLY
from common.sensor import load_csv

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
    create_db_table = SQLExecuteQueryOperator(
        task_id = "create_table_task",
        conn_id = "mysql_default",
        sql     = READ_ONLY.CREATE_SENSOR_TABLE
    )

    @task(task_id="load")
    def _load():
        # csv path 획득
        _conf = get_current_context()["dag_run"].conf or {}
        _csv_path = _conf.get("csv_path")  # 06_multi_dag_transform에서 넘긴 키 이름과 동일해야 함

        if not _csv_path:
            raise ValueError("dag_run.conf에 '_csv_path' 값이 없습니다.")

        else:
            print(f"CSV 결과물이 저장된 경로 : {_csv_path}")


        # 저장
        load_csv( _csv_path )
        pass
    

    # 의존성
    create_db_table >> _load()
    pass


# 함수 호출 (@dag 데코가 연결된 객체를 호출함으로써 DAG 객체가 생성됨)
multi_dag_load()