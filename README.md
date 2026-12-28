# 목표
    - airflow 기본 구성 습득
    - 사용법 습득


# 세팅
    - Dockerfile, package Documents, Docker-compose로 구성

    - Container 명령어
        # 생성 : docker compose up -d --build
        # 삭제 : docker compose down

    - 모듈 설치
        pip install apache-airflow-providers-amazon boto3>=1.35


# Dashboard
    http://localhost:8080

    ID : admin
    PW : 아래 명령어 확인하기
    # docker compose exec airflow cat /opt/airflow/simple_auth_manager_passwords.json.generated


# Airflow 버전별 Task 구성 특징
    - 1.X : task 구성은 오퍼레이터 중심
    - 2.X : task flow 중심으로 오퍼레이터 구성 및 @task 등장 (hybrid 지원)
    - 3.X : task flow SDK 중심으로 API 개편 + 진입로를 일원화하여 @task 생성 (operator를 사용한 hybrid)


# AWS Fargate
    - ESC, EKS 내부에서 실행 환경에 대한 옵션 제공
    - AWS에서 관리하는 콘솔은 따로 없음
    - 특징
        - EC2와 같이 직접 구성하는 서비스가 아님
        - 이미지 생성 -> ECR 등록 -> 필요시 EC2를 이용하여 컨테이너 직접 실행 -> 서버리스 방식으로 실행
        - 비용이 가장 저렴함
        - 구성 -> 테라폼 인프라 생성
            {
                "schema_version": "1.0",
                "record_type": "application_log",
                "event_id": "...",
                "trace_id": "...",
                "run_id": "...",
                "occurred_at": "2026-08-12T16:30:11.123+09:00",
                "generated_at_utc": "2026-08-12T07:30:11.123+00:00",
                "domain": "ecommerce",
                "event_type": "order_created",
                "service": {...},
                "client": {...},
                "request": {
                    "method": "POST",
                    "path": "/api/orders",
                    "request_bytes": 1234
                },
                "response": {
                    "status_code": 201,
                    "latency_ms": 287,
                    "response_bytes": 3590
                },
                "data": {... domain specific ...}  <- 도메인별로 커스텀 구성
            }

    - domain event list
        [ DOMAIN ] : 주요 이벤트 예시
        [ ecommerce ] : product_view, search, add_to_cart, checkout, order_created, payment_completed
        [ finance ] : account_login, balance_inquiry, card_payment, transfer, deposit, withdrawal
        [ smartfactory ] : sensor_reading, equipment_state, quality_inspection, alarm, maintenance_event
        [ game ] : login, session_heartbeat, match_started, match_finished, item_purchase, quest_completed

    - 고려사항
        - 실제 샘플 데이터의 발생 빈도량 등 사전에 상황별 배경을 인지하면 유리함
        - 시간대별 가중치, 평일/주말 가중치 등 간헐적 부스터 발생 (트래픽 상승) 주의

    - 오염 데이터 유형
        missing_field
        null_required
        wrong_type
        invalid_timestamp
        numeric_outlier
        invalid_enum
        negative_latency
        duplicate
        malformed_json
        etc...


# 로그 발생기 + 데이터파이프라인 연결
                       [ Data Source Simulator ]
                    ECS (Fargate) + Python + Faker
              (optional collector : Fluent Bit / Logstash)
                                   |
       +---------------------------+---------------------------+
       |                           |                           |
       v                           v                           v
[File / Batch]              [Event Stream]                [AWS Stream]
  Batch File              Kafka / Amazon MSK          Kinesis Data Streams
 (gzip/bundle)                     |                           |
       |                 +---------+---------+                 |
       |              (Self)               (MSK)               |
       |                 |                   |                 v
       |                 v                   |     +-----------------------+
       |           Kafka Connect             +---->| Amazon Data Firehose  |
       |             (S3 Sink)                     |  Buffer/GZIP/Parquet  |
       |                 |                         |   (or ORC convert)    |
       |                 |                         +-----+-----------+-----+
       +-----------------+-------------------------------+           |
                         |                                           | (optional
                         v                                           |  direct
           +---------------------------+                             |  index)
           |   S3  [ Bronze Layer ]    |                             |
           |  Raw Data (Batch+Stream)  |                             |
           +-------------+-------------+                             |
                         |                                           |
                         v                                           |
           +---------------------------+                             |
           |   ETL / ELT Processing    |                             |
           |  Airflow (Orchestration)  |                             |
           |  Pandas / Polars / Spark  |                             |
           +-------------+-------------+                             |
                         |                                           |
                         v                                           |
           +---------------------------+                             |
           |   S3  [ Silver Layer ]    |                             |
           |  Cleaned / Deduplicated   |                             |
           |   (Parquet / Iceberg)     |                             |
           +-------------+-------------+                             |
                         |                                           |
                         v                                           |
           +---------------------------+                             |
           |    S3  [ Gold Layer ]     |                             |
           |    Business Aggregates    |                             |
           |   (Parquet / Iceberg)     |                             |
           +-------------+-------------+                             |
                         |                                           |
           +-------------+-------------+                             |
           |                           |                             |
           v                           v (ETL sync / load)           v
   [ Amazon Athena ]                   +---------------------> [ OpenSearch ]
           |                                                         |
           v                                                         v
   [ BI Dashboards ]                                      [ Dashboards / Kibana ]
(QuickSight / Superset)                                         (ELK / EFK)


# 단계별 배치 경로(File / Batch) + 스트리밍 경로(Stream / Event)
1. **발생기**
   - 배치: `Python + Faker` on `ECS (Fargate)`
   - 스트리밍: `Python + Faker` on `ECS (Fargate)`
   - 참고: `ELK` / `EFK`는 발생기가 아니라 수집·검색·시각화 스택으로 분리

2. **수집 / 버퍼**
   - 배치: 묶음·압축 후 직접 업로드 (또는 `Fluent Bit` · `Airflow`)
   - 스트리밍: `Kinesis Data Streams` → `Firehose` (또는 `MSK` → `Firehose`, 일반 `Kafka` → `Kafka Connect`)
   - 참고: `Firehose`가 버퍼링 + `Parquet` / `ORC` 변환 담당

3. **Bronze (원본 적재)**
   - 배치: `S3 (bronze/)` 원본 적재
   - 스트리밍: `S3 (bronze/)` 원본 적재 + *(선택)* `OpenSearch` 분기
   - 참고: Batch와 Streaming이 처음 합류하는 지점

4. **가공 (`Airflow` 제어)**
   - 배치: `Pandas` / `Polars` / `Spark`
   - 스트리밍: `Pandas` / `Polars` / `Spark` *(실시간 처리면 `Spark Streaming` · `Flink` 등)*
   - 참고: 정제(`Bronze → Silver`), 집계(`Silver → Gold`)

5. **Silver (정제 데이터)**
   - 배치: `S3 (silver/)` — 스키마 정리·중복 제거
   - 스트리밍: `S3 (silver/)` — 배치와 동일 계층으로 저장
   - 포맷: 컬럼형 포맷(`Parquet` / `Iceberg`) + 파티션

6. **Gold (집계 데이터)**
   - 배치: `S3 (gold/)` — 비즈니스 지표·대시보드용 집계
   - 스트리밍: `S3 (gold/)` — 배치와 동일 계층으로 저장
   - 포맷: 컬럼형 포맷(`Parquet` / `Iceberg`) + 파티션

7. **서빙 / 시각화**
   - 분석 SQL(배치·집계): `Athena` → BI (`QuickSight`, `Superset` 등)
   - 로그 실시간 검색(스트리밍): `OpenSearch` → Dashboards *(S3 직접 조회가 안 되므로 별도 적재 필요)*
   - 참고: 로그 실시간 검색과 분석 SQL의 역할 분리
