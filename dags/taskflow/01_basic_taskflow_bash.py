# 패키지 가져오기
from datetime import timedelta
from airflow.sdk import dag, task
import pendulum
from common.readonly import READ_ONLY

# bash 실행 전용 설정, 명령은 bash command로 지정
from airflow.providers.standard.operators.bash import BashOperator


# DAG 정의 (데코레이터 + 함수)
@dag(
        dag_id = "01_basic_taskflow_bash", # DAG를 구분하는 값으로 고유해야함
        description = "01_basic_taskflow_bash",
        default_args = READ_ONLY.ARGS_OPTION.copy(), # 원본 딕셔너리 오염 방지용 복사본 전달
        schedule = "@daily", # cron 표현식으로 구성 가능함. 정의된 문자열임
        start_date = pendulum.datetime(2026, 12, 20, tz=READ_ONLY.TIME_ZONE_SEOUL),
        catchup = False, # 스케쥴러 시작일 이후 누락된 Task들을 자동 소급 처리 여부 설정
        tags = ["basic", "bash"]
)

def basic_bash():
    # 시간 출력
    @task.bash( task_id="date_print" )
    def task_date_print():
        return "date"

    # task_1 = BashOperator(
    #     task_id="date_print",
    #     bash_command="date"
    # )

    # 5초간 대기
    @task.bash( task_id="delay_5_sec" )
    def task_delay_5_sec():
        return "sleep 5"
    # task_2 = BashOperator(
    #     task_id="delay_5_sec",
    #     bash_command="sleep 5"
    # )

    # 메시지 출력
    @task.bash( task_id="echo_message" )
    def task_echo_messaget():
        return 'echo "HELLO WORLD!"'
    # task_3 = BashOperator(
    #     task_id="echo_message",
    #     bash_command='echo "HELLO WORLD!"'
    # )

    # 의존성 엮기
    # t1 = date_print()
    # t2 = sleep()
    # t3 = echo_print()     
    task_date_print() >> task_delay_5_sec() >> task_echo_messaget()

    pass


# 함수 호출 (@dag 데코가 연결된 객체를 호출함으로써 DAG 객체가 생성됨)
dag_basic_bash = basic_bash()
