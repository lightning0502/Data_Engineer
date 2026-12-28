# cloudwatch에 log를 저장하기 -> log group 필요함

resource "aws_cloudwatch_log_group" "generator" {
    name = local.cloudwatch_log_group_name

    # 로그 보관 기간 -> 이후 자동 삭제
    retention_in_days = var.log_retention_7_days
}