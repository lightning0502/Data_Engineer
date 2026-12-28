from datetime import timedelta
import pendulum
from airflow.sdk import dag, task
from airflow.providers.amazon.aws.transfers.local_to_s3 import LocalFilesystemToS3Operator
from airflow.providers.amazon.aws.hooks.s3 import S3Hook

from common.readonly import READ_ONLY

# 전역 변수
UPLOAD_FILE_NAME = "costs.csv"
UPLOAD_FILE_PATH = f"/opt/airflow/dags/data/{UPLOAD_FILE_NAME}"

# DAG 정의
@dag(
    dag_id = "08_aws_s3_basic", # DAG를 구분하는 값으로 고유해야함
    description = "08_aws_s3_basic -> AWS S3 연계",
    default_args = READ_ONLY.ARGS_OPTION.copy(), # 원본 딕셔너리 오염 방지용 복사본 전달
    schedule = READ_ONLY.SCHEDULE_ONCE,
    start_date = pendulum.datetime(2026, 12, 20, tz=READ_ONLY.KST),
    catchup = False, # 스케쥴러 시작일 이후 누락된 Task들을 자동 소급 처리 여부 설정
    tags = ["S3", "BUCKET"]
)

def aws_s3_basic():
    # operator type task 생성
    task_upload_to_s3 = LocalFilesystemToS3Operator(
        task_id = "task_upload_to_s3",
        filename = UPLOAD_FILE_PATH,
        dest_bucket = READ_ONLY.AWS_BUCKET_NAME,
        dest_key = UPLOAD_FILE_NAME,
        aws_conn_id = READ_ONLY.AWS_CONNECT_ID,
        replace = True
    )

    # task flow style
    @task
    def upload_check_s3():
        # 업로드 체크
        _hook = S3Hook(aws_conn_id = READ_ONLY.AWS_CONNECT_ID)

        _result = _hook.check_for_key(key = UPLOAD_FILE_NAME, bucket_name = READ_ONLY.AWS_BUCKET_NAME)

        if not _result:
            raise FileNotFoundError(f"{UPLOAD_FILE_NAME} 파일 업로드에 실패했습니다.")

        print(f"{UPLOAD_FILE_NAME} 파일 업로드에 성공했습니다.")

        pass

    # dependency
    task_upload_to_s3 >> upload_check_s3()

    pass

# DAG 객체 생성
aws_s3_basic()