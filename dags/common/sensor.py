from datetime import timezone
from airflow.providers.mysql.hooks.mysql import MySqlHook
from pathlib import Path
from common.readonly import READ_ONLY
import pandas as pd
import json

'''
- 센서 데이터 더미 구성
- 테이블 생성 sql등 필요한 사전 데이터, 쿼리문등 준비
'''

# 센서 데이터를 담은 테이블 생성 쿼리
CREATE_SENSOR_TABLE = """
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

def transform_rows( rows ):
    # 섭씨 온도값 => 공식 => 화씨 온도값 계산후 세팅
    # 공식 : °F = (°C × 1.8) + 32
    for row in rows:
        # 데이터 1개 추출
        row["temperature_f"] = ( row["temperature_c"] * 1.8) + 32
        
    return rows


def extract_rows( context ):
    # 센서데이터를 수집한 시간을 ti의 실행시간등 활용
    # 논리날짜 없으면 dag_run 시작일 시간
    base      = context.get("logical_date") or context["dag_run"].start_date
    # 기준시간 => UTC 변환 => MYSQL용 DATETIME 문자열 포멧팅
    timestamp = base.astimezone(timezone.utc).strftime("%Y-%m-%d %H:%M:%S")
    # 더미데이터 (팩토리내 3개 센서 데이터를 한번에 구성->반환, 더미)
    # 섭씨 데이터만 구성 => tranform에서 화씨 데이터를 처리
    rows = [
        {
            "sensor_id":    "oven-sensor-01",
            "timestamp":    timestamp,
            "temperature_c": 150.0
        },
        {
            "sensor_id":    "oven-sensor-02",
            "timestamp":    timestamp,
            "temperature_c": 145.0
        },
        {
            "sensor_id":    "oven-sensor-03",
            "timestamp":    timestamp,
            "temperature_c": 200.0
        }
    ]
    return rows


def load_rows( rows ):
    # 적재할 데이터가 없으면 DB 연결을 열지 않고 바로 반환
    if not rows:
        print("적재할 센서 데이터가 없습니다.")
        return rows

    # 복합 유니크 키(sensor_id, timestamp) 충돌 시 에러 대신 온도값만 갱신(멱등성 보장)
    # MySQL 8.0.20+ 권장 문법인 AS new_row 별칭 사용 (VALUES() deprecation 경고 방지)
    sql = """
        INSERT INTO sensor_readings (sensor_id, timestamp, temperature_c, temperature_f)
        VALUES (%s, %s, %s, %s) AS new_row
        ON DUPLICATE KEY UPDATE
            temperature_c = new_row.temperature_c,
            temperature_f = new_row.temperature_f
    """ # ON DUPLICATE KEY UPDATE == 짧은 시간에 중복 데이터 발생 시 나중 데이터로 업데이트 처리 옵션

    # Airflow UI에 등록한 mysql_default Connection 사용
    hook = MySqlHook(mysql_conn_id="mysql_default")

    # 강사님 코드 version
    # for row in rows:
    #     c = float(row["temperature_c"])
    #     f = float(row["temperature_f"])
    #     hook.run(sql, parameters=(row["sensor_id"], row["timestamp"], c, f, c, f))

    # print(f"Load complete count : {len(rows)}")

    # dict 리스트를 executemany용 튜플 리스트로 변환 (컬럼 순서 일치 필수)
    values = [
        (
            row["sensor_id"],
            row["timestamp"],
            row["temperature_c"],
            row["temperature_f"],
        )
        for row in rows
    ]

    conn = None
    cursor = None

    try:
        conn = hook.get_conn()
        cursor = conn.cursor()
        # 여러 행을 하나의 트랜잭션으로 묶어서 적재
        cursor.executemany(sql, values)
        conn.commit()
        print(f"sensor_readings 적재 완료 (대상: {len(values)}건, rowcount: {cursor.rowcount})")

    except Exception:
        # 적재 중 하나라도 실패하면 전체 롤백 후 Airflow가 태스크 실패로 인식하도록 예외 재발생
        if conn:
            conn.rollback()
        raise

    finally:
        # MySQL 드라이버(pymysql / mysqlclient) 차이와 무관하게 안전하게 자원 정리
        if cursor:
            cursor.close()

        if conn:
            conn.close()

    return rows


def save_json ( _array, _current_context ):
    # 저장 결로 (DAG 별, run_id 별로 관리하도록 구성)
    _safe_run_id = _current_context["run_id"].replace(":", "-")

    # 저장 결로 (DAG 별, run_id 별로 관리하도록 구성)
    # _path = READ_ONLY.DATA_PATH / _current_context["dag"].dag_id / _current_context["run_id"] / "sensor.json"
    _path = READ_ONLY.DATA_PATH / _current_context["dag"].dag_id / _safe_run_id / "sensor.json"

    # 디렉토리 구성
    _path.parent.mkdir(parents=True, exist_ok=True)

    # 파일 생성
    _path.write_text( json.dumps(_array, indent=2), encoding=READ_ONLY.UTF_8 )

    # 문자열로 반환
    return str(_path)



def json_to_csv ( _json_data ):
    # 경로에 대한 파일 로드
    _path = Path( _json_data )
    _rows_data = json.loads( _path.read_text(encoding=READ_ONLY.UTF_8) )

    # 화씨 세팅
    _rows_data = transform_rows( _rows_data )

    # df로 구성 -> CSV로 저장 -> 경로 반환
    _csv_path = _path.with_suffix(".csv") # 확장자 변환
    pd.DataFrame( _rows_data, columns=READ_ONLY.COLUMNS_ARRAY ).to_csv( _csv_path, index=False)

    return str(_csv_path)