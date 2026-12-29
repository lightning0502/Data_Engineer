# 공급자
provider "aws" {
    region = local.default_seoul_region # ap-northeast-2

    default_tags {
      	tags = local.common_tags
    }
}

# multi-AZ 조회
data "aws_availability_zones" "check_multi_az" {
  	state = "available"
}

# [ BRONZE ]
data "aws_caller_identity" "bronze" {
    
}