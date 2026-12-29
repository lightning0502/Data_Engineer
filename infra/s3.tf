# [ BRONZE ] 데이터 레이크 역할 + 브론즈, 실버, 골드 데이터를 저장하는 공간
resource "aws_s3_bucket" "data" { # data <- 안에서 브론즈, 실버, 골드로 나뉘어지므로
    bucket = "${local.project_name}-s3-heehee-${data.aws_caller_identity.bronze.account_id}"

    # bucket 삭제 시, 내부 데이터도 같이 삭제 여부? (프로젝트땐 false)
    force_destroy = true
}

# 외부 public 접근 차단 (내부에서 가능 + 권한이 있는경우에도 가능)
resource "aws_s3_bucket_public_access_block" "public_bucket_data" {
    bucket = aws_s3_bucket.data.id

    # 정책
    block_public_acls = true
    block_public_policy = true
    ignore_public_acls = true
    restrict_public_buckets = true
}