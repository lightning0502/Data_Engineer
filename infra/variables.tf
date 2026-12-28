# terraform 사용 시 사용할 변수 정의

# pem 등 key name
variable "pem_key_name" {
    default = "sun"
}

variable "private_vpc_cidr" {
    default = "10.20.0.0/16"
    description = "VPC CIDR, Fargate 전용"
}

variable "public_subnet_cidr" {
    default = ["10.20.1.0/24", "10.20.2.0/24"]
    description = "multi-AZ를 2개로 지정"
    type = list(string)
}

variable "log_retention_7_days" {
    default = 7
}