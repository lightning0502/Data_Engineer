# KDS (Kinesis Data Stream) : log data를 직접 받아서 스트리밍 처리(shard 설정 -> 전용 회선)하여 firehose로 전달
# on-demand : 데이터 트레픽양 예측 못함 => 자동 샤드수를 조정
# provisioning : 데이터 트레픽양 예측하여서 샤드수 고정


# [ BRONZE ]
resource "aws_kinesis_stream" "bronze_log" {
    name = local.name_kinesis_stream.bronze

    # 구성 방식
    stream_mode_details {
        stream_mode = local.kinesis_stream_mode.provisioned
    }

    shard_count = local.kinesis_shard_count.bronze

    # firehose로 전송하는 데이터가 터졌을 때, 언제까지 보관할 것인가?
    retention_period = local.kinesis_retention_hour.bronze
}


# [ SILVER ]
# silver Kinesis, Firehose
resource "aws_kinesis_stream" "silver_log" {
    name = local.name_kinesis_stream.silver

    # 구성 방식
    stream_mode_details {
        stream_mode = local.kinesis_stream_mode.provisioned
    }

    shard_count = local.kinesis_shard_count.silver

    # firehose로 전송하는 데이터가 터졌을 때, 언제까지 보관할 것인가?
    retention_period = local.kinesis_retention_hour.silver
}


# [ REJECT ]
# REJECT Kinesis, Firehose
resource "aws_kinesis_stream" "silver_reject" {
    name = local.name_kinesis_stream.reject

    # 구성 방식
    stream_mode_details {
        stream_mode = local.kinesis_stream_mode.provisioned
    }

    shard_count = local.kinesis_shard_count.reject

    # firehose로 전송하는 데이터가 터졌을 때, 언제까지 보관할 것인가?
    retention_period = local.kinesis_retention_hour.reject
}