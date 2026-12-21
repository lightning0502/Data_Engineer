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