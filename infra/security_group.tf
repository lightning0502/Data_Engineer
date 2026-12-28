# ECS -> cloudwatch / S3,  Kinesis 등등 내부 서비스로만 전개하며, 외부 연결은 없음

# inbound port 80
resource "aws_security_group" "fargate" {
    name = "${local.project_name}-fargate-security-group"
    description = "fargate only"
    vpc_id = aws_vpc.sun_vpc.id
    tags = {
        Name = "${local.project_name}-fargate-security-group"
    }
}

# ingress 사용하지 않음
resource "aws_vpc_security_group_egress_rule" "fargate_egress" {
    security_group_id = aws_security_group.fargate.id
    cidr_ipv4 = local.all_cidr_ipv4
    ip_protocol = "-1" # 모든 프로토콜
}