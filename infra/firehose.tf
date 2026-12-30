# [ BRONZE ] kinesis로 부터 전달된 데이터를 모아서(버퍼링, 시간|용량 기준) s3로 전송 -> 지연시간 발생함
resource "aws_kinesis_firehose_delivery_stream" "bronze_log" {
    name = local.name_firehose.bronze

    # detail input
    kinesis_source_configuration { 
        # Amazon Resource Name
        kinesis_stream_arn = aws_kinesis_stream.bronze_log.arn

        # 해당 자원의 읽기 권한 가진 role 지정
        role_arn = aws_iam_role.firehose_role.arn
    }

    # output
    destination = "extended_s3"
    extended_s3_configuration {
        bucket_arn = aws_s3_bucket.data.arn
        role_arn = aws_iam_role.firehose_role.arn

        # buffer size, limit timer
        buffering_size = var.firehose_buffer_size
        buffering_interval = var.firehose_buffer_interval

        # data recode zip?
        compression_format = local.firehose_compression_format.g_zip

        # UTC
        custom_time_zone = "Asia/Seoul"

        # S3 bucket 접두사 부여
        # ex) bronze/year=2026/month=12/day=29/hour=14/... -> 열기반 검색 지원 및 데이터 추출 가능
        # Athena 등 다양한 검색 엔진에 사용할 수 있음
        prefix = "bronze/year=!{timestamp:yyyy}/month=!{timestamp:MM}/day=!{timestamp:dd}/hour=!{timestamp:HH}/"

        # s3 버킷내 오류 접두사 부여 -> 컨셉 : 브론즈/실바/골드등 나누지 않고 구성
        error_output_prefix = "error/!{firehose:error-output-type}/year=!{timestamp:yyyy}/month=!{timestamp:MM}/day=!{timestamp:dd}/hour=!{timestamp:HH}/"
    }

    # Firehose가 먼저 구성되도록 의존성 부여
    depends_on = [ aws_iam_role.firehose_role ]
}


# [ SILVER ]
# silver layer에서 정상 데이터가 흘러가는 Kinesis에 연동되는 Firehose 구성
resource "aws_kinesis_firehose_delivery_stream" "silver_log" {
    name = local.name_firehose.silver

    kinesis_source_configuration { 
        kinesis_stream_arn = aws_kinesis_stream.silver_log.arn
        role_arn = aws_iam_role.firehose_role.arn
    }

    destination = "extended_s3"
    extended_s3_configuration {
        bucket_arn = aws_s3_bucket.data.arn
        role_arn = aws_iam_role.firehose_role.arn
        buffering_size = var.firehose_buffer_size
        buffering_interval = var.firehose_buffer_interval
        compression_format = local.firehose_compression_format.g_zip
        custom_time_zone = "Asia/Seoul"
        prefix = "bronze/year=!{timestamp:yyyy}/month=!{timestamp:MM}/day=!{timestamp:dd}/hour=!{timestamp:HH}/"
        error_output_prefix = "error/!{firehose:error-output-type}/year=!{timestamp:yyyy}/month=!{timestamp:MM}/day=!{timestamp:dd}/hour=!{timestamp:HH}/"
    }

    depends_on = [ aws_iam_role.firehose_role ]
}



# [ REJECT ]
# silver layer의 비정상 데이터 처리의 Firehose 구성
resource "aws_kinesis_firehose_delivery_stream" "silver_reject_log" {
    name = local.name_firehose.reject

    kinesis_source_configuration { 
        kinesis_stream_arn = aws_kinesis_stream.silver_reject.arn
        role_arn = aws_iam_role.firehose_role.arn
    }

    destination = "extended_s3"
    extended_s3_configuration {
        bucket_arn = aws_s3_bucket.data.arn
        role_arn = aws_iam_role.firehose_role.arn
        buffering_size = var.firehose_buffer_size
        buffering_interval = var.firehose_buffer_interval
        compression_format = local.firehose_compression_format.g_zip
        custom_time_zone = "Asia/Seoul"
        prefix = "bronze/year=!{timestamp:yyyy}/month=!{timestamp:MM}/day=!{timestamp:dd}/hour=!{timestamp:HH}/"
        error_output_prefix = "error/!{firehose:error-output-type}/year=!{timestamp:yyyy}/month=!{timestamp:MM}/day=!{timestamp:dd}/hour=!{timestamp:HH}/"
    }

    depends_on = [ aws_iam_role.firehose_role ]
}