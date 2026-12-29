# terraform 사용 시 사용할 변수 정의

# pem 등 key name
variable "pem_key_name" {
    default = "sun"
}

variable "default_seoul_region" {
    type    = string
    default = "ap-northeast-2" # 1번은 도쿄, 2번은 서울, 3 : 오사카
}

variable "private_vpc_cidr" {
    default = "10.20.0.0/16"
    description = "VPC CIDR, Fargate 전용"
}

variable "public_subnet_cidr" {
    default = ["10.0.1.0/24", "10.0.2.0/24"]
    description = "multi-AZ를 2개로 지정"
    type = list(string)
}

variable "log_retention_7_days" {
    default = 7
}

# Fargate only
variable "ecs_task_cpu" {
    default = "512"
    description = "instance type이 아니라 순수 용량 (0.5 vCPU)"
}

variable "ecs_task_memory" {
    default = "1024"
    description = "Mib" # 1Mib == 1초당 1,000개의 레코드
}

variable "ecs_image_tag" {
    default = "latest"
    description = "image tag -> latest version"
}

variable "kinesis_shard_count" {
    default = 1
    description = "Kinesis data stream shard count"
}

variable "kinesis_retention_hour" {
    default = 24
    description = "Kinesis data stream -> Firehose에 전송 후 실패 시 데이터 보관 시간값"
}

variable "firehose_buffer_size" {
    default = 1
    description = "최소 1 MiB ~ 최대 128 MiB, 권장 5 MiB, 해당 크기만큼 쌓이면 강제 전송"
}

variable "firehose_buffer_interval" {
    default = 60
    description = "최소 0초 ~ 최대 900초, 권장 300초, 해당 시간동안 대기한 후 강제 전송"
}