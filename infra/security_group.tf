# inbound port 80
resource "aws_security_group" "public_aws_load_balancer" {
    vpc_id = aws_vpc.sun_vpc.id
    name = "${local.readonly_name}-sg-public-aws-load-balancer"

    tags = {
      "Name" = upper("${local.readonly_name}-sg-public-aws-load-balancer")
    }

    ingress {
        description = "HTTP from internet"
        protocol = "tcp"
        from_port = local.port_http_80
        to_port = local.port_http_80
        cidr_blocks = ["${local.all_cidr_ipv4}"]
    }

    egress {
        protocol = "-1"
        from_port = 0
        to_port = 0
        cidr_blocks = ["${local.all_cidr_ipv4}"]
    }
}


# web : inbound port 80
resource "aws_security_group" "security_group_web" {
    vpc_id = aws_vpc.sun_vpc.id
    name = "${local.readonly_name}-security-group-web"

    tags = {
      "Name" = upper("${local.readonly_name}-security-group-web")
    }
    
    ingress {
        description = "HTTP from public ALB"
        protocol    = "tcp"
        from_port   = local.port_http_80
        to_port     = local.port_http_80
        # public ALB 보안그룹 지정 -> 접근성 제한
        security_groups = [ aws_security_group.public_aws_load_balancer.id ]
    }

    egress {
        protocol    = "-1"
        from_port   = 0
        to_port     = 0
        cidr_blocks = [ "0.0.0.0/0" ]
    }
}


# internal ALB : inbound port 8000
resource "aws_security_group" "sg_internal_aws_load_balancer" {
    vpc_id = aws_vpc.sun_vpc.id
    name = "${local.readonly_name}-internal-aws-load-balancer"

    tags = {
      "Name" = upper("${local.readonly_name}-internal-aws-load-balancer")
    }

    ingress {
        description = "WAS request from WEB"
        protocol    = "tcp"
        from_port   = local.port_8000
        to_port     = local.port_8000
        # web 보안그룹 지정 -> 접근성 제한
        security_groups = [ aws_security_group.security_group_web.id ]
    }

    egress {
        protocol    = "-1"
        from_port   = 0
        to_port     = 0
        cidr_blocks = [ "0.0.0.0/0" ]
    }
}


# was
resource "aws_security_group" "security_group_was" {
    vpc_id = aws_vpc.sun_vpc.id
    name = "${local.readonly_name}-security-group-was"

    tags = {
      "Name" = upper("${local.readonly_name}-security-group-was")
    }

    ingress {
        description = "APP traffic from internal ALB"
        protocol = "tcp"
        from_port = local.port_8000
        to_port = local.port_8000

        # internal ALB -> WAS
        security_groups = [ aws_security_group.sg_internal_aws_load_balancer.id ]
    }

    egress {
        protocol = "-1"
        from_port = 0
        to_port = 0
        cidr_blocks = ["${local.all_cidr_ipv4}"]
    }
}

resource "aws_security_group" "security_group_rds" {
    vpc_id = aws_vpc.sun_vpc.id
    name = "${local.readonly_name}-security-group-rds"
    
    tags = {
      "Name" = upper("${local.readonly_name}-security-group-rds")
    }

    ingress {
        description = "MySQL(DB) traffic from WAS"
        protocol = "tcp"
        from_port = local.port_3306
        to_port = local.port_3306

        # internal ALB -> WAS
        security_groups = [ aws_security_group.security_group_was.id ]
    }

    egress {
        protocol = "-1"
        from_port = 0
        to_port = 0
        cidr_blocks = ["${local.all_cidr_ipv4}"]
    }
}