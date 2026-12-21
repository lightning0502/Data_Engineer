# /opt/airflow/dags/common/readonly.py
from dataclasses import dataclass
from datetime import timedelta
from typing import Final

@dataclass(frozen=True)
class ReadOnlyConfig:
    # 재시도 대기 시간(분)
    RETRY_DEALY_5_MIN : int = 5

    # 기본 타임존 설정
    TIME_ZONE_SEOUL : str = "Asia/Seoul"

    # 기본값 설정
    ARGS_OPTION : Final = {
        "owner" : "AI-CP2-12-SUN",
        "depends_on_past" : False, # DAG 실행이 이전 DAG의 성공을 대기하지 않음
        "retries" : 1, # Task 실패 시, 최초 시도 외에 최대 반복 카운트 설정
        "retry_delay" : timedelta(minutes = RETRY_DEALY_5_MIN), # 실패 후 재시도 시간 설정
    }

# 읽기 전용 설정 인스턴스 생성
READ_ONLY = ReadOnlyConfig()