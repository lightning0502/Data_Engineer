# Identity and Access Management
# 권한, 역할, 정책, 프로필 등등 구성 -> SSM session manager를 사용하도록 IAM role 정의 -> 프로필 구성

# EC2 정책 조회 (return JSON)
data "aws_iam_policy_document" "ecs_task_assume" {
    statement {
            effect = "Allow" # 허가
            actions = [ "sts:AssumeRole"]

            # EKS 서비스에서만 해당 역활을 사용하도록 허가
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