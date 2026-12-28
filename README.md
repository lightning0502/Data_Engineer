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

    -  로그 발생기 + 데이터파이프라인 연결
            Data Source Simulator
        Fargate + Python/Faker /  E`L`K, E`F`K
                      │ <- (다양한 출력 방향으로 전개)
    ┌─────────────────┼─────────────────┐
    │                 │                 │
    ▼                 ▼                 ▼
    S3              Kinesis            Kafka
File/Batch         AWS Stream       Event Stream
    │                 │                 │
    └───────────────┬─┴─────────────────┘
                    ▼
               Bronze Layer
                    │
            ETL / ELT Processing
           Pandas / Polars / Spark   <- Ai에게 요청해서 구성, 챕터 4에서 진행
                    │
                  Silver
                    │
                   Gold
                    │
            Athena / OpenSearch / BI
    
    - Fargate(python + ECS) -> Kinesis -> Firehose -> S3 (bronze layer)