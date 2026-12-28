

from datetime import timedelta
import pendulum
from airflow.sdk import dag, task

# S3 내에 저장된 특정 객체를 감시
from airflow.providers.amazon.aws.sensors.s3 import S3KeySensor

# S3 내에 특정 객체 삭제
from airflow.providers.amazon.aws.operators.s3 import S3DeleteObjectsOperator, S3Hook

from common.readonly import READ_ONLY

# DAG 정의
@dag(
    dag_id = "09_aws_s3_consumer", # DAG를 구분하는 값으로 고유해야함
    description = "09_aws_s3_consumer -> AWS S3 연계",
    default_args = READ_ONLY.ARGS_OPTION.copy(), # 원본 딕셔너리 오염 방지용 복사본 전달
    schedule = READ_ONLY.SCHEDULE_DAILY,
    start_date = pendulum.datetime(2026, 12, 25, tz=READ_ONLY.KST),
    catchup = False, # 스케쥴러 시작일 이후 누락된 Task들을 자동 소급 처리 여부 설정
    tags = ["S3", "BUCKET", "consumer"]
)

def aws_s3_consumer():
    # operator type task 생성
    wait_for_trigger = S3KeySensor(
        task_id = "wait_for_trigger",
        bucket_key = READ_ONLY.UPLOAD_FILE_NAME,
        bucket_name = READ_ONLY.AWS_BUCKET_NAME,
        aws_conn_id = READ_ONLY.AWS_CONNECT_ID,

        # sensor interval settings
        poke_interval = 10, # second
        mode = "reschedule", # 위의 확인 간격 사이에 스케쥴 재할당
        timeout = 60 * 10 # minute
    )

    # task flow style
    @task
    def extract_data():
        # 업로드 체크
        _hook = S3Hook(aws_conn_id = READ_ONLY.AWS_CONNECT_ID)

        _data = _hook.check_for_key(key = READ_ONLY.UPLOAD_FILE_NAME, bucket_name = READ_ONLY.AWS_BUCKET_NAME)
        print(_data)

        pass


    # 해당 객체 삭제 -> 최초 상태를 유지 -> 센서 작동 준비
    delete_data = S3DeleteObjectsOperator(
        task_id = "delete_data",
        keys    = [READ_ONLY.UPLOAD_FILE_NAME],
        bucket  = READ_ONLY.AWS_BUCKET_NAME,
        aws_conn_id = READ_ONLY.AWS_CONNECT_ID
    )

    # dependency (감지 -> 읽기 및 처리 -> 삭제)
    wait_for_trigger >> extract_data() >> delete_data

    pass

# DAG 객체 생성
aws_s3_consumer()