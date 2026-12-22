# 패키지 가져오기
import pendulum

from datetime import timedelta
from airflow.sdk import dag, task, get_current_context
from airflow.providers.standard.operators.trigger_dagrun import TriggerDagRunOperator
from common.readonly import READ_ONLY
from common.sensor import extract_rows, save_json

# DAG 정의 (데코레이터 + 함수)
@dag(
        dag_id = "06_multi_dag_extract", # DAG를 구분하는 값으로 고유해야함
        description = "06_multi_dag_extract",
        default_args = READ_ONLY.ARGS_OPTION.copy(), # 원본 딕셔너리 오염 방지용 복사본 전달
        schedule = READ_ONLY.SCHEDULE_ONCE,
        start_date = pendulum.datetime(2026, 12, 20, tz=READ_ONLY.KST),
        catchup = False, # 스케쥴러 시작일 이후 누락된 Task들을 자동 소급 처리 여부 설정
        tags = ["multi", "ETL", "extract"]
)

def multi_dag_extract():
    @task(task_id="extract")
    def _extract_to_path():
        _context = get_current_context()
        _rows = extract_rows(_context)
        _path = save_json( _rows, _context )
        return _path


    _json_path = _extract_to_path()
    
    # TriggerDagRunOperator를 이용하여 다음 DAG 가동
    _trigger = TriggerDagRunOperator(
        task_id = "trigger_transform",
        trigger_dag_id = "06_multi_dag_transform",   # 2번 DAG 구동하겠다 지정
        conf    = { "json_path" : _json_path },       # DAG 구동시 전달할 데이터 구성        
        trigger_run_id = "from__{{ run_id }}",       # 누가 2번 dag를 가동시키는지 트리거 원인(시작) id
        skip_when_already_exists=True,               # 위에서 설정한 run_id가 이미 존재하면 생략
        logical_date=None,                           # 별도의 논리적 날짜 세팅 x (run_id에 이미 존재함)
        fail_when_dag_is_paused=True,                # 대상 DAG(2번)이 pause 상태면 오류로 처리
        wait_for_completion=False                    # DAG가 완료될때까지 대기 보장 x
    )

    # 의존성
    _json_path >> _trigger

    pass


# 함수 호출 (@dag 데코가 연결된 객체를 호출함으로써 DAG 객체가 생성됨)
multi_dag_extract()