# 패키지 가져오기
import pendulum

from datetime import timedelta
from airflow.sdk import dag, task, get_current_context
from common.readonly import READ_ONLY
from common.sensor import json_to_csv
from airflow.providers.standard.operators.trigger_dagrun import TriggerDagRunOperator

# DAG 정의 (데코레이터 + 함수)
@dag(
        dag_id = "06_multi_dag_transform", # DAG를 구분하는 값으로 고유해야함
        description = "06_multi_dag_transform",
        default_args = READ_ONLY.ARGS_OPTION.copy(), # 원본 딕셔너리 오염 방지용 복사본 전달
        schedule = READ_ONLY.SCHEDULE_ONCE,
        start_date = pendulum.datetime(2026, 12, 20, tz=READ_ONLY.KST),
        catchup = False, # 스케쥴러 시작일 이후 누락된 Task들을 자동 소급 처리 여부 설정
        tags = ["multi", "ETL", "transform"]
)

def multi_dag_transform():
    @task(task_id="transform")
    def _transform():
        _conf = get_current_context()["dag_run"].conf or {}
        _json_path = _conf.get("json_path")  # 06_multi_dag_extract에서 넘긴 키 이름과 동일해야 함

        if not _json_path:
            raise ValueError("dag_run.conf에 'json_path' 값이 없습니다.")

        else:
            print(f"DAG 1의 결과물이 저장된 경로 : {_json_path}")

        # 해당 경로에서 파일을 읽기 + 획득한 데이터를 변환처리(전처리) -> 화씨 데이터 구성 + json -> CSV로 변환후 경로값 반환
        return json_to_csv(_json_path)

    _path_csv = _transform()

    _trigger = TriggerDagRunOperator(
        task_id = "trigger_load",
        trigger_dag_id = "06_multi_dag_load",        # DAG 구동하겠다 지정
        conf    = { "json_path" : _path_csv },        # DAG 구동시 전달할 데이터 구성        
        trigger_run_id = "from__{{ run_id }}",       # 누가 3번 dag를 가동시키는지 트리거 원인(시작) id
        skip_when_already_exists=True,               # 위에서 설정한 run_id가 이미 존재하면 생략
        logical_date=None,                           # 별도의 논리적 날짜 세팅 x (run_id에 이미 존재함)
        fail_when_dag_is_paused=True,                # 대상 DAG(2번)이 pause 상태면 오류로 처리
        wait_for_completion=False                    # DAG가 완료될때까지 대기 보장 x
    )

    # 의존성
    _path_csv >> _trigger

    pass


# 함수 호출 (@dag 데코가 연결된 객체를 호출함으로써 DAG 객체가 생성됨)
multi_dag_transform()