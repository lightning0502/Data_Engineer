# 권한 관련 (Flink, Firehose, Kinesis) + 역할 및 reject data 관리까지 관련된 Firehose 구성부

# silver layer 정상 데이터
data "aws_iam_policy_document" "silver_firehose_assume" {
    statement {
            effect = "Allow" # 허가
            actions = [ "sts:AssumeRole"]

            principals {
                type = "Service"
                identifiers = ["firehose.amazonaws.com"]
        }
    }
}
resource "aws_iam_role" "silver_firehose_role" {
    name = "${local.project_name}-silver-firehose-role" # 고유한 값 필요
    assume_role_policy = data.aws_iam_policy_document.silver_firehose_assume.json
}
data "aws_iam_policy_document" "silver_policy" {
    # Kinesis read
    statement {
        effect = "Allow" # 허가
        actions = [
            "kinesis:DescribeStreamSummary",
            "kinesis:DescribeStream",
            "kinesis:GetShardIterator",
            "kinesis:GetRecords",
            "kinesis:ListShards"
        ]

        # 특정 리소스(target)에 대해서만 권한 허가
        resources = [ aws_kinesis_stream.silver_log.arn ]
    }

    # S3 write
    statement {
        effect = "Allow" # 허가
        actions = [
            "s3:AbortMultipartUpload",
            "s3:GetBucketLocation",
            "s3:ListBucket",
            "s3:PutObject"
        ]
        resources = [
            # 해당 버킷에만 쓰기 권한
            aws_s3_bucket.data.arn,

            # 해당 버킷 이하 모든 경로
            "${aws_s3_bucket.data.arn}/*"
        ]    
    }

    # Glue 관련 권한 추가 (스키마 정보 획득), JSON -> parguet 변환 처리
    statement {
        effect = "Allow" # 허가
        actions = [
            "glue:GetTable",
            "glue:GetTableVersion",
            "glue:GetTableVersions",
        ]
        resources = ["*"]    
    }
}
resource "aws_iam_role_policy" "silver_firehose_policy" {
    name = "${local.project_name}-silver-firehose-policy"
    role = aws_iam_role.silver_firehose_role.id
    policy = data.aws_iam_policy_document.silver_policy.json
}



# silver layer 비정상 데이터 (reject)
data "aws_iam_policy_document" "silver_reject_firehose_assume" {
    statement {
            effect = "Allow" # 허가
            actions = [ "sts:AssumeRole"]

            principals {
                type = "Service"
                identifiers = ["firehose.amazonaws.com"]
        }
    }
}
resource "aws_iam_role" "silver_reject_firehose_role" {
    name = "${local.project_name}-silver-reject-firehose-role" # 고유한 값 필요
    assume_role_policy = data.aws_iam_policy_document.silver_reject_firehose_assume.json
}
data "aws_iam_policy_document" "silver_reject__policy" {
    # Kinesis read
    statement {
        effect = "Allow" # 허가
        actions = [
            "kinesis:DescribeStreamSummary",
            "kinesis:DescribeStream",
            "kinesis:GetShardIterator",
            "kinesis:GetRecords",
            "kinesis:ListShards"
        ]

        # 특정 리소스(target)에 대해서만 권한 허가
        resources = [ aws_kinesis_stream.silver_reject.arn ]
    }

    # S3 write
    statement {
        effect = "Allow" # 허가
        actions = [ # 오류 데이터는 형태 변환을 하지 않음!
            "s3:AbortMultipartUpload",
            "s3:GetBucketLocation",
            "s3:ListBucket",
            "s3:PutObject"
        ]
        resources = [
            aws_s3_bucket.data.arn,
            "${aws_s3_bucket.data.arn}/*"
        ]    
    }
}
resource "aws_iam_role_policy" "silver_reject_firehose_policy" {
    name = "${local.project_name}-silver-reject-firehose-policy"
    role = aws_iam_role.silver_reject_firehose_role.id
    policy = data.aws_iam_policy_document.silver_reject__policy.json
}