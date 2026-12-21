# 패키지 가져오기
from datetime import timedelta
from airflow.sdk import dag, task, get_current_context
import pendulum
from common.readonly import READ_ONLY

# DAG 정의 (데코레이터 + 함수)
@dag(
        dag_id = "02_python_xcom", # DAG를 구분하는 값으로 고유해야함
        description = "02_python_xcom",
        default_args = READ_ONLY.ARGS_OPTION.copy(), # 원본 딕셔너리 오염 방지용 복사본 전달
        schedule = "@daily", # cron 표현식으로 구성 가능함. 정의된 문자열임
        start_date = pendulum.datetime(2026, 12, 20, tz=READ_ONLY.TIME_ZONE_SEOUL),
        catchup = False, # 스케쥴러 시작일 이후 누락된 Task들을 자동 소급 처리 여부 설정
        tags = ["basic", "bash"]
)

def basic_bash():
    @task.python(task_id="task_extract")
    def __extract():
        # 내부 정보 및 메타정보 접근 가능
        _context = get_current_context()

        # task instance 참조값
        _task_instance = _context["ti"]

        # 2) 다른 특정 Task가 XCom에 올린 값 직접 꺼내기
        _pulled_value = _task_instance.xcom_pull(task_ids="특정한_TASK_ID")

        # DAG run 고유 삭별 문자열
        _run_id = _context["run_id"]

        # 논리적 날짜 조회 or 시작 날짜 조회
        base_date = _context.get("logical_date") or _context["dag_run"].start_date

        # ds를 기반으로 format 형식 지정
        yyyy_mm_dd = _context.get("ds") or base_date.strftime("%Y-%m-%d")
        yyyymmdd = _context.get("ds_nodash") or base_date.strftime("%Y%m%d")

        # KST 시간대로 base_date값 출력
        kst = pendulum.instance(base_date).in_timezone(pendulum.timezone(READ_ONLY.TIME_ZONE_SEOUL))

        return f"yyyy_mm_dd : {yyyy_mm_dd} / yyyymmdd : {yyyymmdd} / kst : {kst} / run ID : {_run_id} / task_date_print : {_task_instance}"

    @task.python(task_id="task_transform")
    def __transform( _data):
        return print(f"transform : {_data}")

    # 의존성 엮기
    __data = __extract()
    __transform( __data )

    pass


# 함수 호출 (@dag 데코가 연결된 객체를 호출함으로써 DAG 객체가 생성됨)
dag_basic_bash = basic_bash()