# 목표
    - 다양한 도메인에 대응하는 로그 생성기
    - Fargate + ECR + ECS를 활용하여 로그 발생시킴 (서버리스)
    - script -> Run / stop / option 부여
    - 인프라 구성은 테라폼으로 진행
    - log는 Cloudwatch에 기록 -> S3 등으로 확장시킴 (other branch)
    - 로그 생성 -> bronze layer(Kinesis, Firehose, S3) -> Silver Layer (pandas / spark 등), S3 (Flink / lambda) -> Gold Layer (Athena, Opensearch)


# Script command
ex) .\scripts\run-local.bat finance 60 5 0.02 both 1
.\scripts\run-local.bat [app_domains.py_이름] [duration_second] [rps_5] [corruption_0.02_2%] [output_both(표준_출력+파일)] [time_scale_1]



# setting
    - local PC에서 .\scripts\run-local.bat -> 구동 테스트 OK 필수
    - 인프라 구성 : terraform plan -> OK 필수
    - 세팅 .\scripts\setup.bat


# AWS Fargate
- ECS, EKS 내부에서 실행 환경에 대한 선택 옵션
- 관리 콘솔이 AWS에서는 없음
- 특징
    - EC2와 같이 직접 구성 하는 서비스 x
    - 이미지 생성 => ECR 등록 => 필요시 ECS를 이용하여 컨테이너 직접 실행 -> `서버리스` 방식으로 실행
    - 비용 가장 저렴
    - 구성 => 테라폼 구성 (인프라 구성)


# 로그 생성기 (JSON format)
    ```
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
    ```

## 도메인별 이벤트
    [ DOMAIN ] :  주요 이벤트 예시
    [ ecommerce ] : product_view, search, add_to_cart, checkout, order_created, payment_completed |
    [ finance ] : account_login, balance_inquiry, card_payment, transfer, deposit, withdrawal |
    [ smartfactory ] : sensor_reading, equipment_state, quality_inspection, alarm, maintenance_event |
    [ game ] : login, session_heartbeat, match_started, match_finished, item_purchase, quest_completed |


## 로그 발생
    - 고려 사항
        - 실제 샘플 데이터, 발생 빈도등 상황 사전에 인지 하면 유리(실제적 데이터 구성)
        - 시간대별 가중치
        - 평일/주말 가중치
        - 간혈적 부스터 발생(트레픽 상승)
    - 예
        - 이커머스 : 점심/저녁 시간대 트레픽 증가, 주말 감소
        - 금융 : 평일 주간 시간 증가, 주말 감소
        - 팩토리 : 24시간 일정, 
        - 게임 : 저녁/야간 피크, 주말 증가세
        - 이른 트레픽은 2배 3배등 설정하여 가중 처리 필요

## 오염 데이터
- 비율 지정=> 3% 비율로 생산등 구성 가능
    - 오염 유형
        ```
            missing_field
            null_required
            wrong_type
            invalid_timestamp
            numeric_outlier
            invalid_enum
            negative_latency
            duplicate
            malformed_json
        ...

# 로그 발생기 + 데이터파이프라인 연결
```
              Data Source Simulator
              Fargate + Python/Faker /  E`L`K, E`F`K
                      │ <- (다양한 출력 방향으로 전개)
    ┌─────────────────┼─────────────────┐
    │                 │                 │
    ▼                 ▼                 ▼
    S3              Kinesis            Kafka
File/Batch         AWS Stream       Event Stream
    │                 │                 │
    └─────────────┬───┴─────────────────┘
                  ▼
            Bronze Layer (law 데이터 적제, s3 저장)
                  │
          ETL / ELT Processing
      Pandas / Polars / Spark   <- Ai에게 요청해서 구성, 챕터 4에서 진행
                  │
                Silver
                  │
                Gold
                  │
    Athena / OpenSearch / BI   <- 데이터를 필요로 하는 고객에게 전달
```
Fargate(python+ecs등) -> Kinesis -> firehose -> S3(Bronze Layer)



- setup.bat|sh
    - run-generator.bat|sh 위해서 사전 세팅
        - Docker 기반 구동후 진행
        - 인프라 구성(테라폼), 이미지(로그제너레이터 포함) 도커로 생성 > 푸시

- run-generator.bat|sh
    - fargate로 로그 생성 내용

- 처리 순서
    - terraform init
    - terraform apply
        - ECR 저장소 생성
        - CES / Fargate 구동을 위한 세부 인프라 구성
    - ECR 로그인
    - Docker 활용하여 build
    - ECR Image push


# 로그 제너레이터 + Infra 구조
```
/
    ├ generator/
    │   └ app/                     # 실제 제너레이터 구성 코드
    │      ├ __init__.py
    │      ├ main.py               # 전체 실행, 제어 담당, 엔트리포인트
    │      ├ config.py             # 환경변수, 설정등 관리 담당
    │      ├ common.py             # 공통 로그 필드 생성
    │      ├ corruption.py         # 오염 데이터 생성
    │      ├ traffic.py            # 데이터 발생 속도 제어
    │      ├ output.py             # 데이터 출력 및 전송 -> 파이프 연결
    │      │
    │      └ domains/
    │          ├ __init__.py
    │          ├ ecommerce.py        # 이커머스 도메인 제너레이터
    │          ├ finance.py          # 금융 도메인 제너레이터
    │          ├ game.py             # 게임 도메인 제너레이터
    │          └ smartfactory.py     # 스마트팩토리 도메인 제너레이터
    │
    ├ Dockerfile              # 이미지 구성을 위한 도커파일
    ├ requirements.txt        # 설치 패키지
    │
    ├ infra/
    │   ├ variables.tf
    │   ├ version.tf
    │   ├ provider.tf
    │   ├ locals.tf
    │   ├ securitygroup.tf
    │   ├ vpc.tf
    │   ├ iam.tf
    │   ├ logs.tf
    │   ├ ecr.tf                # 로그 생성기를 가진 이미지를 저장하는 저장소
    │   ├ output.tf
    │   └ ecs.tf                # Cluster 구성 -> 이미지를 가져와서 컨테이너가 구동되는 실행 환경(fargate)을 제공
    │                           -> 1회성 (서버리스, 상시 운영하지 않음 -> 사용한 만큼 내는 저렴한 비용)
    │
    ├ output/                       # 생성된 log data
    └ scripts/
        ├ run-generator.bat | sh    # setup이 ECR에 올려둔 이미지를 ECS(Fargate)에서 실행해 로그를 생성하는 스크립트
        ├ run-local.bat | sh        # 명령어에 인자값을 넣어서 local PC에서 log 생성하는 스크립트
        └ setup.bat | sh            # Terraform 인프라 생성 + ECR 로그인 + Docker 이미지 빌드 및 ECR 푸시 (초기 세팅)
```