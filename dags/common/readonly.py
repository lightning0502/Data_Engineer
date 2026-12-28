# /opt/airflow/dags/common/readonly.py
from dataclasses import dataclass
from datetime import timedelta
import pendulum
from typing import ClassVar
from pathlib import Path

# from dataclasses import dataclass, field
#     KST : pendulum.Timezone = field(default_factory=lambda: pendulum.timezone("Asia/Seoul"))
    

@dataclass(frozen=True)
class __ReadOnlyConfig:
    # 재시도 대기 시간(분)
    RETRY_DEALY_1_MIN : int = 1

    # 기본 타임존 설정
    KST : ClassVar[pendulum.Timezone] = pendulum.timezone("Asia/Seoul")

    # 스케줄 프리셋 설정 (수동 실행 / 1회 / 매시간 / 매일 / 매주 / 매월 / 매년), cron 표현식으로 구성 가능함. 정의된 문자열임
    SCHEDULE_NONE : str | None = None
    SCHEDULE_ONCE : str = "@once"
    SCHEDULE_HOURLY : str = "@hourly"
    SCHEDULE_DAILY : str = "@daily"
    SCHEDULE_WEEKLY : str = "@weekly"
    SCHEDULE_MONTHLY : str = "@monthly"
    SCHEDULE_YEARLY : str = "@yearly"

    # 센서 데이터를 담은 테이블 생성 쿼리
    CREATE_SENSOR_TABLE : str = """
        CREATE TABLE IF NOT EXISTS sensor_readings (
            id INT AUTO_INCREMENT PRIMARY KEY,
            sensor_id VARCHAR(50) NOT NULL,
            timestamp DATETIME NOT NULL,
            temperature_c FLOAT NOT NULL,
            temperature_f FLOAT NOT NULL,
            created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
            UNIQUE KEY uq_sensor_timestamp (sensor_id, timestamp)
        );
    """

    # JSON 타입 입력 : {"region_name" : "ap-northeast-2"}
    AWS_CONNECT_ID = "aws_default"
    AWS_BUCKET_NAME = "ai-cp2-12-bucket"
    UPLOAD_FILE_NAME = "sensor_data.csv"

    # 데이터 위치 지정, 컨테이너 위치를 고려하여 호스트 PC와 공유해야 노출 됨
    DATA_PATH : ClassVar[Path] = Path("/opt/airflow/data")

    COLUMNS_ARRAY : ClassVar[list[str]] = ["sensor_id","timestamp","temperature_c","temperature_f"]

    API_SERVER_URL = "http://ai-api-server:8000/predict" # .yaml에 선언된 services 안에 이름을 내부적으로 사용함
    MY_SQL_CONNECTION_ID = "mysql_default" # airflow dashboard에 사전 등록했었음

    # 고객 테이블
    CREATE_CREDIT_USERS = """
    CREATE TABLE IF NOT EXISTS demo_credit_users (
        user_id VARCHAR(50) PRIMARY KEY,
        income INT NOT NULL,
        loan_amount INT NOT NULL,
        credit_score INT NULL,
        grade VARCHAR(1) NULL,
        updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP
    );
    """


    DUMMY_USER_DATA_ARRAY = [
        # ("이름", 연봉(만 원), 대출금(만 원))
        ("김민수", 3200, 1000),      # 신입 직장인 (3,200만 / 1,000만)
        ("이서윤", 4500, 5000),      # 일반 직장인
        ("박준호", 6000, 15000),     # 중견 직장인 / 주담대 수준
        ("최수빈", 2800, 0),         # 저소득 / 무대출
        ("정태현", 8500, 30000),     # 고연봉 / 주택 대출
        ("강다은", 0, 0),            # 엣지: 무소득 / 무대출
        ("조유진", 3800, 2000),      # 일반 직장인 / 소액 대출
        ("윤민재", 5200, 42000),     # 엣지: 소득 대비 과다 대출
        ("장서연", 7200, 8000),      # 안정적 소득 / 보통 대출
        ("임현우", 12000, 40000),    # 억대 연봉 (1억 2천 / 4억)
        ("한지연", 9500, 12000),     # 준고소득 / 보통 대출
        ("오진성", 2400, 3000),      # 사회초년생 / 소액 대출
        ("신예림", 4100, 0),         # 무대출 직장인
        ("송지훈", 15000, 60000),    # 고소득 / 고대출 (1억 5천 / 6억)
        ("배수현", 25000, 80000),    # 초고소득 (2억 5천 / 8억)
        ("류성민", 5500, 18000),     # 보통 소득 / 일반 대출
        ("문지아", 40000, 50000),    # 상한선 테스트 (4억 / 5억)
        ("서준영", 60000, 120000),   # 상한선 테스트 (6억 / 12억)
        ("홍길동", 0, 5000),         # 엣지: 무소득 / 대출 보유
        ("권도윤", 80000, 20000),    # 상한선 도달 테스트 (8억 / 2억)
    ]

    UTF_8 : str = "UTF-8"

    # 기본값 설정
    ARGS_OPTION = {
        "owner" : "AI-CP2-12-SUN",
        "depends_on_past" : False, # DAG 실행이 이전 DAG의 성공을 대기하지 않음
        "retries" : 1, # Task 실패 시, 최초 시도 외에 최대 반복 카운트 설정
        "retry_delay" : timedelta(minutes = RETRY_DEALY_1_MIN), # 실패 후 재시도 시간 설정
    }

# 읽기 전용 설정 인스턴스 생성
READ_ONLY = __ReadOnlyConfig()