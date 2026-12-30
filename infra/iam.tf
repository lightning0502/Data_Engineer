# Identity and Access Management
# 권한, 역할, 정책, 프로필 등등 구성 -> SSM session manager를 사용하도록 IAM role 정의 -> 프로필 구성

# EC2 정책 조회 (return JSON)
data "aws_iam_policy_document" "ecs_task_assume" {
    statement {
            effect = "Allow" # 허가
            actions = [ "sts:AssumeRole"]

            principals {
            type = "Service"
            identifiers = ["ecs-tasks.amazonaws.com"]
        }
    }
}

# Role 생성
resource "aws_iam_role" "ecs_role" {
    name = "${local.project_name}-ecs-role" # 고유한 값 필요
    assume_role_policy = data.aws_iam_policy_document.ecs_task_assume.json
}


# 특정 정책에 연결 + SSM 기능 추가
resource "aws_iam_role_policy_attachment" "ecs_attachment" {
    role = aws_iam_role.ecs_role.name

    # AWS가 사전에 정의한 정책(AmazonECSTaskExecutionRolePolicy)을 연결하여 모든 권한 획득
    policy_arn = "arn:aws:iam::aws:policy/service-role/AmazonECSTaskExecutionRolePolicy"
}


# [ BRONZE ] Firehose 기본 role / policy 추가
data "aws_iam_policy_document" "firehose_assume" {
    statement {
            effect = "Allow" # 허가
            actions = [ "sts:AssumeRole"]

            principals {
                type = "Service"
                identifiers = ["firehose.amazonaws.com"]
        }
    }
}
resource "aws_iam_role" "firehose_role" {
    name = "${local.project_name}-firehose-role" # 고유한 값 필요
    assume_role_policy = data.aws_iam_policy_document.firehose_assume.json
}

# Firehose 입력은 Kinesis, 출력은 S3(저장 / 전송) 권한 설정
data "aws_iam_policy_document" "kinesis_firehose_s3_policy" {
    # Kinesis read
    statement {
        effect = "Allow" # 허가
        actions = [
            "kinesis:DescribeStream",
            "kinesis:GetShardIterator",
            "kinesis:GetRecords",
            "kinesis:ListShards"
        ]

        # 특정 리소스(target)에 대해서만 권한 허가
        resources = [ aws_kinesis_stream.bronze_log.arn ]
    }

    # S3 write
    statement {
        effect = "Allow" # 허가
        actions = [
            "s3:AbortMultipartUpload",
            "s3:GetBucketLocation",
            "s3:ListBucket",
            "s3:PutObject"
        ]
        resources = [
            # 해당 버킷에만 쓰기 권한 
            aws_s3_bucket.data.arn,

            # 해당 버킷 이하 모든 경로
            "${aws_s3_bucket.data.arn}/*"
        ]    
    }
}

# Firehose role에 kinesis_firehose_s3_policy를 연결하여 해당 role이 모두 사용되도록 구성
resource "aws_iam_role_policy" "firehose_policy" {
    name = "${local.project_name}-kinesis-firehose-s3-policy"
    role = aws_iam_role.firehose_role.id
    policy = data.aws_iam_policy_document.kinesis_firehose_s3_policy.json
}

# ECS task -> Kinesis 로그 전송(write) 관련 role & policy 추가
resource "aws_iam_role" "ecs_task_kinesis" {
    name = "${local.project_name}-ecs-task-kinesis"
    assume_role_policy = data.aws_iam_policy_document.ecs_task_assume.json
}

# Kinesis 데이터를 put하는 권한
# Firehose 입력은 Kinesis, 출력은 S3(저장 / 전송) 권한 설정
data "aws_iam_policy_document" "ecs_task_kinesis" {
    # Kinesis write
    statement {
        effect = "Allow" # 허가
        actions = [
            "kinesis:PutRecords",
            "kinesis:PutRecord",
        ]

        # 특정 리소스(target)에 대해서만 권한 허가
        resources = [ aws_kinesis_stream.bronze_log.arn ]
    }
}
resource "aws_iam_role_policy" "ecs_task_kinesis" {
    name = "${local.project_name}-ecs-task-kinesis-write"
    role = aws_iam_role.ecs_task_kinesis.id
    policy = data.aws_iam_policy_document.ecs_task_kinesis.json
}