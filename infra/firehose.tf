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
        error_output_prefix = "error/bronze/!{firehose:error-output-type}/year=!{timestamp:yyyy}/month=!{timestamp:MM}/day=!{timestamp:dd}/hour=!{timestamp:HH}/"
    }

    # Firehose가 먼저 구성되도록 의존성 부여
    depends_on = [ aws_iam_role_policy.firehose_policy ]
}


# [ SILVER ]
# silver layer에서 정상 데이터가 흘러가는 Kinesis에 연동되는 Firehose 구성
resource "aws_kinesis_firehose_delivery_stream" "silver_log" {
    name = local.name_firehose.silver

    kinesis_source_configuration { 
        kinesis_stream_arn = aws_kinesis_stream.silver_log.arn
        role_arn = aws_iam_role.silver_firehose_role.arn
    }

    destination = "extended_s3"
    extended_s3_configuration {
        bucket_arn = aws_s3_bucket.data.arn
        role_arn = aws_iam_role.silver_firehose_role.arn
        buffering_size = var.firehose_buffer_size
        buffering_interval = var.firehose_buffer_interval

        # parquet 형식, 압축 snappy -> glue 연동되어서 처리
        compression_format = local.firehose_compression_format.parquet

        # glue 관련 설정
        data_format_conversion_configuration {
            # data format 변환 기능 활성화
            enabled = true

            # data input format 설정
            input_format_configuration {
                deserializer {
                    open_x_json_ser_de {
                        # 대/소문자 구분하지 않고 소문자로 변화 후 처리
                        case_insensitive = true

                        # Json에 포함된 "."을 "_"로 변환 하지 않겠다
                        convert_dots_in_json_keys_to_underscores = false
                    }
                }
            }

            # json -> parquet으로 변환 시 참조할 schema 설정
            schema_configuration {
                database_name = aws_glue_catalog_database.silver.name
                table_name = aws_glue_catalog_table.silver.name

                # Firehose에서 glue data catalog에 접근하기 위한 권한
                role_arn = aws_iam_role.silver_firehose_role.arn
                region = local.default_seoul_region
                version_id = "LATEST"
            }

            # output format 설정
            output_format_configuration {
                serializer {
                    # column 기반 저장 형식
                    parquet_ser_de {
                        compression = local.firehose_compression_format.snappy
                    }
                }
            }
        }

        custom_time_zone = "Asia/Seoul"
        prefix = "silver/year=!{timestamp:yyyy}/month=!{timestamp:MM}/day=!{timestamp:dd}/hour=!{timestamp:HH}/"
        error_output_prefix = "error/silver/!{firehose:error-output-type}/year=!{timestamp:yyyy}/month=!{timestamp:MM}/day=!{timestamp:dd}/hour=!{timestamp:HH}/"
    }

    depends_on = [ aws_iam_role_policy.silver_firehose_policy ]
}



# [ REJECT ]
# silver layer의 비정상 데이터 처리의 Firehose 구성
resource "aws_kinesis_firehose_delivery_stream" "silver_reject_log" {
    name = local.name_firehose.reject

    kinesis_source_configuration { 
        kinesis_stream_arn = aws_kinesis_stream.silver_reject.arn
        role_arn = aws_iam_role.silver_reject_firehose_role.arn
    }

    destination = "extended_s3"
    extended_s3_configuration {
        bucket_arn = aws_s3_bucket.data.arn
        role_arn = aws_iam_role.silver_reject_firehose_role.arn
        buffering_size = var.firehose_buffer_size
        buffering_interval = var.firehose_buffer_interval
        compression_format = local.firehose_compression_format.g_zip
        custom_time_zone = "Asia/Seoul"
        prefix = "rejected/year=!{timestamp:yyyy}/month=!{timestamp:MM}/day=!{timestamp:dd}/hour=!{timestamp:HH}/"
        error_output_prefix = "error/rejected/!{firehose:error-output-type}/year=!{timestamp:yyyy}/month=!{timestamp:MM}/day=!{timestamp:dd}/hour=!{timestamp:HH}/"
    }

    depends_on = [ aws_iam_role_policy.silver_reject_firehose_policy ]
}