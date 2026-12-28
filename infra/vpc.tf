# VPC 생성
resource "aws_vpc" "sun_vpc" {
    tags = { Name = "${local.project_name}-VPC" }

    # IPv4 CIDR block
    cidr_block = "10.0.0.0/16"

    # 추가 구성 설정
    enable_dns_hostnames = true
    enable_dns_support = true
    enable_network_address_usage_metrics = true
}


# subnet
resource "aws_subnet" "public_subnet" {
    # 암묵적 의존성 on -> 서브넷은 반드시 VPC 소속이여야함
    vpc_id = aws_vpc.sun_vpc.id

    # IPv4 CIDR block n개 준비 -> multi AZ, tag 순서대로 구성
    count = length(var.public_subnet_cidr)

    # AZ(가용 영역) 지정, 각 region에 존재하는 subnet(a, c)을 꼭 지정해줘야함!
    availability_zone = local.availability_zones[count.index]
    cidr_block = var.public_subnet_cidr[count.index]

    # public IP 할당 (map type으로 관리 true + default == false)
    map_public_ip_on_launch = true

    tags = { Name = "${local.project_name}-public-subnet-${count.index}" }
}


# public internet gateway
resource "aws_internet_gateway" "igw_public" {
    tags = { Name = "${local.project_name}-igw-public" }
    vpc_id = aws_vpc.sun_vpc.id # 소속
}


# public route table + association
resource "aws_route_table" "public_route_table" {
    tags = { Name = "${local.project_name}-public-route-table" }
    vpc_id = aws_vpc.sun_vpc.id # 소속

    # route table <--> internet gateway 연결부
    route {
        cidr_block = local.all_cidr_ipv4
        gateway_id = aws_internet_gateway.igw_public.id
    }
}
resource "aws_route_table_association" "public_association" {
    # 반복문 멀티로 구성
    count = length(aws_subnet.public_subnet)
    subnet_id = aws_subnet.public_subnet[count.index].id
    route_table_id = aws_route_table.public_route_table.id
}