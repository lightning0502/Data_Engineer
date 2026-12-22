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

    # 데이터 위치 지정, 컨테이너 위치를 고려하여 호스트 PC와 공유해야 노출 됨
    DATA_PATH : ClassVar[Path] = Path("/opt/airflow/data")

    COLUMNS_ARRAY : ClassVar[list[str]] = ["sensor_id","timestamp","temperature_c","temperature_f"]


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