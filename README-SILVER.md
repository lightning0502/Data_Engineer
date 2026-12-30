# 목표 시스템
```
    로그 생성기 (fargate, ECS)
            ↓
        Kinesis
            ↓
        firehose  →  s3 bronze (raw data) : 원본 데이터 보관 (기간 설정->정책)
            ↓
        Kinesis
            ↓
        flink → 비정상 데이터 Kinesis → firehose → s3 rejected
        (검증/정제/변환등 전처리 수행, 실시간 스트리밍에서 데이터 전처리 수행 서비스)
            ↓
    정상 데이터 Kinesis
            ↓
        firehose
            ↓
        s3 silver (transform data) : 전처리된 데이터 보관 -> 골드로 진행 단계
```
```
        [AWS ECR]
      Docker Image
            │
            ▼
        [ECS / Fargate]
      Python 로그 생성기
 정상 데이터 + 오염 데이터 생성
            │
            ▼
[Kinesis Data Streams - Raw]
            │
            ├── [Firehose - Bronze]
            │         │
            │         ▼
            │    [S3 - Bronze]
            │     원본 데이터 / GZIP
            │
            └── [Apache Flink 1.20]
                        │
                        │ 데이터 검증 및 정제
                        │
    비정상(오염) ────────┴────────── 정상 데이터
        │                               │
        ▼                               ▼
[Kinesis - Rejected]           [Kinesis - Silver]
        │                               │
        ▼                               ▼
[Firehose - Rejected]          [Firehose - Silver] ◀── [Glue Data Catalog]
        │                               │                 JSON → Parquet
        │                               │                   스키마 정의
        ▼                               ▼   
[S3 - Rejected]                    [S3 - Silver]
오염 데이터 / GZIP             정제 데이터 / Parquet(Snappy)    
```

# flink
- 대상 : 실시간/대용량 스트리밍 데이터
- 목표 : 실행 가능한 분석 정보를 확보하기 위해 데이터 전처리/정제등 작업 수행
- 특징 : 
    - 거의 지연 없다, 실시간 처리
    - 실시간 스트림 처리: Kinesis에서 들어오는 데이터를 계속 읽으면서 즉시 처리
    - Stateful Processing: 이전 이벤트 상태를 기억하면서 집계·판단 가능
    - Event Time 지원: 데이터가 실제 발생한 시간을 기준으로 처리 가능
    - Window 처리: 1분, 5분, 1시간 단위 집계 같은 작업에 강함
    - Checkpoint / 장애 복구: 처리 상태를 저장해서 장애 후 이어서 처리 가능
    - Exactly-once 처리 지원: 중복이나 누락을 최소화하는 신뢰성 높은 스트림 처리 가능
    - `대용량 처리에 적합`: 지속적인 고속 이벤트 처리에 Lambda보다 유리
    - 복잡한 처리 가능: 필터링, 변환, 집계, 조인, 이상 탐지 등에 적합

- 실시간성
    - 실시간 처리 : flink(고비용), lambda(서버리스(컴퓨팅 용량 제한존재), 저비용)
        - 코드를 외부에서 작성(라이브러리(패키지) 추가) => 업로드
        - 언어 : 자바, 파이썬, node등... 
    - 실시간 처리 필요 없다면 -> airflow를 사용하여 pandas/polars/spark로 처리


# Infra 구성도
    infra/
        ├ variables.tf
        ├ version.tf
        ├ provider.tf
        ├ locals.tf
        ├ securitygroup.tf
        ├ vpc.tf
        ├ iam.tf
        ├ logs.tf
        ├ ecr.tf
        ├ output.tf
        ├ kinesis.tf        
        ├ firehose.tf
        ├ silver.tf         # new!
        ├ rejected.tf       # new!
        ├ flink.tf          # new!
        ├ flink-iam.tf      # new!
        ├ flink-logs.tf     # new!
        ├ glue-silver.tf    # new!
        ├ s3.tf
        └ ecs.tf

