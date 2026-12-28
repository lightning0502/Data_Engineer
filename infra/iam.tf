# Identity and Access Management
# 권한, 역할, 정책, 프로필 등등 구성 -> SSM session manager를 사용하도록 IAM role 정의 -> 프로필 구성

# EC2 정책 조회 (return JSON)
data "aws_iam_policy_document" "policy_document" {
    statement {
        actions = [ "sts:AssumeRole" ] # 장책 조회 시 기본적인 고정 값!

        # 각종 서비스 조회
        principals {
            type = "Service"
            identifiers = ["ec2.amazonaws.com"] # 서비스_이름.amazonaws.com 가능!
        }
    }
}

# Role 생성
resource "aws_iam_role" "iam_role" {
    name = "${local.readonly_name}-ec2-ssm-role" # 고유한 값 필요
    assume_role_policy = data.aws_iam_policy_document.policy_document.json
}


# 특정 정책에 연결 + SSM 기능 추가
resource "aws_iam_role_policy_attachment" "policy_attachment" {
    role = aws_iam_role.iam_role.name

    # SSM을 사용하기위해 AWS가 정의한 관리형 IAM 정책의 Amazon resource name
    # arn : aws : [서비스_이름] : [Region] : aws : [policy (IAM 권한 정책)] / [정책_이름 (AmazonSSMManagedInstanceCore)]
    policy_arn = "arn:aws:iam::aws:policy/AmazonSSMManagedInstanceCore"
}

# 프로필 구성 (체크 할 수도 있음)
resource "aws_iam_instance_profile" "instance_profile" {
    # 역할
    role = aws_iam_role.iam_role.name

    # 이름
    name = "${local.readonly_name}-ec2-ssm-profile"
}



