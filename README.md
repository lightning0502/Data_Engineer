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