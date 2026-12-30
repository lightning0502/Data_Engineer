locals {
    readonly_name = "ai-cp2-12-sun"

    # IP, PORT
    all_cidr_ipv4 = "0.0.0.0/0"
    port_ssh_22 = 22 # SSH
    port_http_80 = 80 # HTTP
    port_https_443 = 443 # HTTPS
    port_8000 = 8000 # WEB -> WAS
    port_3306 = 3306 # WAS -> DB

    cpu_check_web_per = 50
    cpu_check_was_per = 60

    subnet_public = {
        a = "10.0.1.0/24"
        c = "10.0.2.0/24"
    }

    subnet_app = {
        a = "10.0.11.0/24"
        c = "10.0.12.0/24"
    }

    subnet_db = {
        a = "10.0.21.0/24"
        c = "10.0.22.0/24"
    }

    environment = {
        DEV = "dev"
        STG = "stg"
        PRD = "prd"
    }

    project_name = "${local.readonly_name}-log-generator"

    common_tags = {
        Project     = local.project_name
        Environment = "${local.environment.DEV}"
        ManageBy    = "Terraform"
    }

    default_seoul_region = "ap-northeast-2" # 1번은 도쿄, 2번은 서울, 3 : 오사카

    name_kinesis_stream = {
        bronze = "${local.project_name}-kinesis-bronze"
        silver = "${local.project_name}-kinesis-silver"
        reject = "${local.project_name}-kinesis-silver-reject"
    }
    name_firehose = {
        bronze = "${local.project_name}-firehose-bronze"
        silver = "${local.project_name}-firehose-silver"
        reject = "${local.project_name}-firehose-silver-reject"
    }

    # Kinesis stream 구성 방식
    kinesis_stream_mode = {
        provisioned = "PROVISIONED" # 샤드 수 직접 지정
        on_demand   = "ON_DEMAND"   # 트래픽에 맞춰 자동 확장
    }

    firehose_compression_format = {
        g_zip = "GZIP" # 압축함
        un_zip = "UNCOMPRESSED" # 원본 그대로
        parquet = "UNCOMPRESSED" # 원본 그대로
        snappy = "SNAPPY"
    }

    # [ SILVER ] Glue Data Catalog 테이블 설정
    glue_table_type = {
        external_table = "EXTERNAL_TABLE" # S3에 실제 파일, Glue에는 메타데이터만 관리 (표준)
        managed_table  = "MANAGED_TABLE"  # 카탈로그·엔진이 데이터 생명주기까지 함께 관리
        virtual_view   = "VIRTUAL_VIEW"   # 실제 데이터 없이 SQL 쿼리 정의만 저장하는 뷰
    }

    # "Kinesis data stream shard count"
    kinesis_shard_count = {
        bronze = 1
        silver = 2
        reject = 1
    }

    # "Kinesis data stream -> Firehose에 전송 후 실패 시 데이터 보관 시간값"
    kinesis_retention_hour = {
        bronze = 24
        silver = 48
        reject = 32
    }

    # availability_zones = {
    #     a = "${local.default_seoul_region}a" 
    #     # b = "${local.default_seoul_region}b" # t2 지원 안 함
    #     c = "${local.default_seoul_region}c"
    #     # d = "${local.default_seoul_region}d"
    # }
    availability_zones = slice(
        data.aws_availability_zones.check_multi_az.names, 0, length(var.public_subnet_cidr)
    )

    # ECR 클러스터 이름
    ecr_cluster_name = "${local.readonly_name}-cluster"

    # Fargate 작업의 task 이름
    fargate_task_name = "${local.readonly_name}-task"

    # ECR 저장소 이름
    ecr_repository_name = "${local.readonly_name}-repository"

    # Cloudwatch 로그 그룹
    cloudwatch_log_group_name = "/ecs/${local.readonly_name}"

    # ECS task mode
    ecr_task_mode = {
        awsvpc = "awsvpc" # Task마다 독립적인 ENI, private IP, SG등을 할당 -> 고유하게 작동하도록 보장
        bridge = "bridge" # Docker 브릿지 네트워크 사용
        host = "host" # EC2 host 네트워크 공유
        none = "none" # 사용 안 함
    }

    ### EC2 instance 유형 #########################################################################
    ec2 = {
        # T2 계열 (구세대 범용 버스터블 - 프리티어 실습용)
        t2 = {
            nano    = "t2.nano"
            micro   = "t2.micro"
            small   = "t2.small"
            medium  = "t2.medium"
            large   = "t2.large"
            xlarge  = "t2.xlarge"
            two_xlarge = "t2.2xlarge"
        }

        # T3 계열 (범용 버스터블 - Intel)
        t3 = {
            nano    = "t3.nano"
            micro   = "t3.micro"
            small   = "t3.small"
            medium  = "t3.medium"
            large   = "t3.large"
            xlarge  = "t3.xlarge"
            two_xlarge = "t3.2xlarge" # 숫자로 시작하는 키(2xlarge)는 점(.) 접근 불가하므로 이름 조정
        }

        # T3a 계열 (AMD 기반 - T3 대비 저렴)
        t3a = {
            nano   = "t3a.nano"
            micro  = "t3a.micro"
            small  = "t3a.small"
            medium = "t3a.medium"
            large  = "t3a.large"
        }

        # T4g 계열 (ARM Graviton 기반 - 가성비)
        t4g = {
            nano   = "t4g.nano"
            micro  = "t4g.micro"
            small  = "t4g.small"
            medium = "t4g.medium"
            large  = "t4g.large"
        }

        # M6i 계열 (범용 고정 성능)
        m6i = {
            large   = "m6i.large"
            xlarge  = "m6i.xlarge"
            two_xlarge = "m6i.2xlarge"
        }

        # C6i 계열 (컴퓨팅 최적화)
        c6i = {
            large   = "c6i.large"
            xlarge  = "c6i.xlarge"
            two_xlarge = "c6i.2xlarge"
        }

        # R6i 계열 (메모리 최적화)
        r6i = {
            large   = "r6i.large"
            xlarge  = "r6i.xlarge"
            two_xlarge = "r6i.2xlarge"
        }
    }
}