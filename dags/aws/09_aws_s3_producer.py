
from datetime import timedelta
import pendulum
from airflow.sdk import dag, task
from airflow.providers.amazon.aws.hooks.s3 import S3Hook
from airflow.providers.amazon.aws.transfers.local_to_s3 import LocalFilesystemToS3Operator

from common.readonly import READ_ONLY

# 전역 변수
DATA_PATH   = "/opt/airflow/data"
LOCAL_PATH  = f"{DATA_PATH}/{READ_ONLY.UPLOAD_FILE_NAME}" # 컨테이너 내부 파일 실경로

# DAG 정의
@dag(
    dag_id = "09_aws_s3_producer", # DAG를 구분하는 값으로 고유해야함
    description = "09_aws_s3_producer -> AWS S3 연계",
    default_args = READ_ONLY.ARGS_OPTION.copy(), # 원본 딕셔너리 오염 방지용 복사본 전달
    schedule = READ_ONLY.SCHEDULE_DAILY,
    start_date = pendulum.datetime(2026, 12, 25, tz=READ_ONLY.KST),
    catchup = False, # 스케쥴러 시작일 이후 누락된 Task들을 자동 소급 처리 여부 설정
    tags = ["S3", "BUCKET", "producer"]
)

def aws_s3_producer():
    # data generator
    @task.bash
    def create_gara_csv_data():
        # $(date -u +%FT%TZ) : UTC 형식으로 년월일시분초 format으로 출력
        return f"""
            set -e                                          # 저장 명령 실패 시 중단
            mkdir -p {DATA_PATH}                            # 저장 폴더 생성
            echo "id,timestamp,value" > {LOCAL_PATH}        # csv에 기록 (column)
            echo "1,$(date -u +%FT%TZ),100" >> {LOCAL_PATH} # csv에 기록 (data part)
            echo "2,$(date -u +%FT%TZ),500" >> {LOCAL_PATH} # csv에 기록 (data part)
            cat {LOCAL_PATH}
        """

    upload_to_s3 = LocalFilesystemToS3Operator(
        task_id     = "upload_to_s3",   # task 고유 ID
        filename    = LOCAL_PATH,       # 업로드할 로컬 파일 경로
        dest_bucket = READ_ONLY.AWS_BUCKET_NAME,      # 저장할 버킷 위치
        dest_key    = READ_ONLY.UPLOAD_FILE_NAME, # 저장된 객체간 고유한 키
        aws_conn_id = READ_ONLY.AWS_CONNECT_ID,      # aws 연결 커넥션 정보
        replace     = True              # 동일 객체가 존재하면 덮어쓰기
    )

    # task flow style
    @task
    def upload_check_s3():
        # 업로드 체크
        _hook = S3Hook(aws_conn_id = READ_ONLY.AWS_CONNECT_ID)

        _result = _hook.check_for_key(key = READ_ONLY.UPLOAD_FILE_NAME, bucket_name = READ_ONLY.AWS_BUCKET_NAME)

        if not _result:
            raise FileNotFoundError(f"{READ_ONLY.UPLOAD_FILE_NAME} 파일 업로드에 실패했습니다.")

        print(f"{READ_ONLY.UPLOAD_FILE_NAME} 파일 업로드에 성공했습니다.")

        pass

    # dependency
    create_gara_csv_data() >> upload_to_s3 >> upload_check_s3()

    pass

# DAG 객체 생성
aws_s3_producer()