# 패키지 가져오기
from datetime import timedelta
from airflow.sdk import dag, task, get_current_context
import pendulum
from common.readonly import READ_ONLY

# DAG 정의 (데코레이터 + 함수)
@dag(
        dag_id = "03_basic_context_jinja_macro", # DAG를 구분하는 값으로 고유해야함
        description = "03_basic_context_jinja_macro",
        default_args = READ_ONLY.ARGS_OPTION.copy(), # 원본 딕셔너리 오염 방지용 복사본 전달
        schedule = READ_ONLY.SCHEDULE_ONCE,
        start_date = pendulum.datetime(2026, 12, 20, tz=READ_ONLY.TIME_ZONE_SEOUL),
        catchup = False, # 스케쥴러 시작일 이후 누락된 Task들을 자동 소급 처리 여부 설정
        tags = ["basic", "jinja", "macro"]
)

# jinja는 Flask, django, FastAPI의 템플릿 엔진 + LLM 프롬프트도 지원
def basic_context_jinja_macro():
    # 정의
    @task.bash(task_id="jinja_used_task")
    def jinja_used(): # jinja template {{ 값 }} or {% 코드 %}
        return (
            "echo '기본일 : {{ ds }}';"
            "echo 'TASK ID : {{ ti.task_id }}'"
        )

    # 생성

    # 의존성
    jinja_used()

    pass


# 함수 호출 (@dag 데코가 연결된 객체를 호출함으로써 DAG 객체가 생성됨)
basic_context_jinja_macro()