# terminal -> terraform plan 명령어에 의한 각종 정보 출력

# 인프라 구성 후 생성되는 동적 + 변수 값 출력
output "common_tags" {
    description = "모든 자원에 삽입되는 공용 태그"
    value = local.common_tags
}

output "azs" {
    value       = local.availability_zones
    description = "멀티 az 사용값들"
}
# 인프라 구성후 출력값
output "public_alb_url" {
    value       = "http://${aws_lb.public_load_balancer.dns_name}"
    description = "브라우저상 접속 주소"
}

output "public_ALB_DNS" {
    value = aws_lb.public_load_balancer.dns_name
}

output "RDS_endpoint" {
    value = aws_db_instance.db_instance.endpoint
}

output "RDS_secret_arn" {
    value = try( aws_db_instance.db_instance.master_user_secret[0].secret_arn, null )
}