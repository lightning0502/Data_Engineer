# [setup.bat 필수] ECR 저장소 URL (ecr.tf의 리소스 라벨: ecr_generator)
output "ecr_repository_url" {
    value = aws_ecr_repository.ecr_generator.repository_url
}

# [run-generator.bat 필수] ECS 클러스터 이름 (apply 로그 확인: ecs_generator)
output "ecs_cluster_name" {
    value = aws_ecs_cluster.ecs_generator.name
}

# [run-generator.bat 필수] Fargate 보안 그룹 ID (apply 로그 확인: fargate)
output "security_group_id" {
    value = aws_security_group.fargate.id
}

# [run-generator.bat 필수] 퍼블릭 서브넷 ID 목록 (vpc.tf 확인: public_subnet)
output "public_subnet_ids" {
    value = aws_subnet.public_subnet[*].id
}

# [run-generator.bat 선택/로그 확인용] CloudWatch 로그 그룹 이름 (locals.tf 확인)
# 나중에 ecs.tf/cloudwatch.tf 리소스 참조로 바꿔도 됨: aws_cloudwatch_log_group.<라벨>.name
output "cloudwatch_log_group" {
    value = local.cloudwatch_log_group_name
}

# [run-generator.bat 필수] ecs.tf 코드를 아직 못 봐서 주석 처리해 둠
# setup.bat 통과에는 영향 없고, run-generator.bat 돌리기 전에 아래 <라벨>만 ecs.tf의
output "ecs_task_definition_arn" {
    value = aws_ecs_task_definition.ecs_task.arn
}


output "public_subnet_ids_csv" {
    value = join(",", aws_subnet.public_subnet[*].id)
}

# [ BRONZE ]
output "kinesis_stream_name" {
    value = aws_kinesis_stream.bronze_log.name
}
output "kinesis_stream_arn" {
    value = aws_kinesis_stream.bronze_log.arn
}
output "firehose_name" {
    value = aws_kinesis_firehose_delivery_stream.bronze_log.name
}
output "s3_bucket_name" {
    value = aws_s3_bucket.data.bucket
}