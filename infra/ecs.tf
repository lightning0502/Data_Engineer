# 컨테이너 실행 환경 제공

# 클러스터 생성
resource "aws_ecs_cluster" "ecs_generator" {
    name = local.ecr_cluster_name
}


# Fargate에서 실행할 로그 생성기 컨테이너에 대한 실행 명세서
resource "aws_ecs_task_definition" "ecs_task" {
    family = local.fargate_task_name

    # using Fargate
    requires_compatibilities = ["FARGATE"]

    # 각 Fargate 태스크에 전용 네트워크 인터페이스(ENI)와 IP를 붙이는 모드, Multi-AZ 분산은 run-generator.bat이 넘기는 subnets=[%SUBNET_CSV%] 쪽이 담당
    network_mode = local.ecr_task_mode.awsvpc

    # 컴퓨팅 용량 지정
    cpu = var.ecs_task_cpu
    memory = var.ecs_task_memory
    runtime_platform { # serverless role
        operating_system_family = "LINUX" # 컨테이너의 OS
        cpu_architecture = "X86_64"
    }

    # 권한 설정 (ECS 기본, ECR pull, cloudwatch log 기록)
    execution_role_arn = aws_iam_role.ecs_role.arn

    # [ BRONZE ] container 내부에서 python이 가동되어 log data를 Kinesis로 전송하는 권한
    task_role_arn = aws_iam_role.ecs_task_kinesis.arn

    # 컨테이너 상세 정의서
    container_definitions = jsonencode([
        {
            name      = "log-generator"
            image     = "${aws_ecr_repository.ecr_generator.repository_url}:${var.ecs_image_tag}"
            
            # 이 컨테이너는 해당 Task의 필수여야한다!
            essential = true

            environment = [
                { name = "DOMAIN", value = "ecommerce" },
                { name = "DURATION_SECONDS", value = "300" },
                { name = "MAX_EVENTS", value = "0" },
                { name = "BASE_RPS", value = "2.0" },
                { name = "TIME_SCALE", value = "1.0" },
                { name = "CORRUPTION_RATE", value = "0.03" },
                { name = "INCLUDE_CORRUPTION_LABEL", value = "false" },
                { name = "OUTPUT_MODE", value = "stdout" },
                { name = "LOG_FILE", value = "/tmp/generated-logs.jsonl" },
                { name = "TIMEZONE", value = "Asia/Seoul" },
                { name = "FAKER_LOCALE", value = "ko_KR" },
                { name = "ENVIRONMENT", value = "simulation" },
                { name = "RUN_ID", value = "manual" },

                # [ BRONZE ] Kinesis 기능 활성화
                { name = "KINESIS_ENABLED", value = "true" },

                # [ BRONZE ] Data Put을 위해 Kinesis 이름 추가
                { name = "KINESIS_STREAM_NAME", value = aws_kinesis_stream.bronze_log.name }
            ]

            # Cloudwatch에 대한 log 전송 설정
            logConfiguration = {
                logDriver = "awslogs"
                options = {
                    # 로그가 전달되는 그룹 리전
                    "awslogs-group"         = aws_cloudwatch_log_group.generator.name
                    "awslogs-region"        = local.default_seoul_region
                    "awslogs-stream-prefix" = "generator"
                }
            }
        }
    ])
}