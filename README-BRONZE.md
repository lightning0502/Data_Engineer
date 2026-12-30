# 개요
    - log_generator branch는 데이터 로그를 cloutwatch에 저장하고 있음 -> 모니터링 용도이며 데이터 파이프라인 관점에서는 비효율적
    - S3에 다이렉트 저장하면 IO 증가 -> 비용 증가 -> 비효율적
    - [ 해결 ]
        - 실시간 스트리밍 수집 서비스 활용 : Kinesis, Kafka
        - 데이터를 모아서(시간, 용량 기준 등) 한번에 S3로 저장 : Firehose
        - Streaming Ingestion
        - AS-IS : Log-generator -> Kinesis -> Firehose -> S3
        - TO-BE : Log-generator -> Kinesis -> Flink(대용량 실시간 전처리) or lambda -> Kinesis -> Firehose -> S3


# 목표시스템 
    - 메달리온 아키텍처 기반에서 데이터 파이프라인를 구성하여 브론즈 레이어까지 구성
    ```
                                        ┌→ CloudWatch Logs
                                        │   운영/디버깅
    `Fargate(ECS task) log generator` ──┤
                                        │
                                        └→ Kinesis
                                            │
                                            │
                                            ↓
                                            Firehose
                                            ↓
                                            S3 : bronze layer (메달리온 아킥텍처 기반)
                                        
    ```

# 메달리온 아키텍처
    - 데이터 레이크하우스에서 데이터를 브론즈(Bronze) → 실버(Silver) → 골드(Gold) 세 계층으로 나누어 `점진적으로 정제하고 품질을 높이는 데이터 설계 패턴`
    - 메달리온 아키텍처(Medallion Architecture) 3 Layer
        - 브론즈(Bronze, 원시 데이터)
            - 수집한 원본을 거의 변형 없이 적재하는 구간
            - 오염데이터는 별도 관리

        - 실버(Silver, 정제·표준화 데이터)
            - 중복 제거, 결측치·이상치 처리, 스키마 검증, 시간대/형식 표준화, 소스 간 조인을 거쳐 전사 기준의 '단일 진실 공급원(Single Source of Truth)'
            - pandas/polars/spark등 데이터 처리 모듈 필요
            - 처리 시간 및 빈도에 따라 airflow 가동
            - athena, opensearch, pandas/polars/spark => lamdba, spark(emr)등 서비스 활용

        - 골드(Gold, 비즈니스 최적화 데이터)
            - 모델 학습용, 데이터 분석용, 대시보드(관제)용, 보고서기반(의사결정을 위한)등...
            - athena, opensearch, pandas/polars/spark => lamdba, spark(emr)등 서비스 활용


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
        ├ kinesis.tf        # new!
        ├ firehose.tf       # new!
        ├ s3.tf             # new!
        └ ecs.tf


# 패키지 추가
    - boto3 : ECS task -> Kinesis 전송에 필요한 부분임


# how to use
    1. .\scripts\setup.bat
    2. .\scripts\run-generator.bat game 100 10 0.05
    3. 데이터 파이프라인 흐름 -> 대시보드 확인(Kinesis, Firehose)
    4. 로그 확인
        - partition : S3 bucket/bronze/... 폴더
        - 실시간 로그 확인 : cloutwatch : aws logs tail "/ecs/ai-cp2-12-log-generator" --follow --region "ap-northeast-2"