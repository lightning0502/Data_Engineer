# SQL, API Server 통신 등 필요한 모듈 제공

import json
import os
from urllib.request import Request, urlopen
from airflow.providers.mysql.hooks.mysql import MySqlHook
from common.readonly import READ_ONLY
from common.sensor import json_to_csv


def api_init():
    _hook = MySqlHook(mysql_conn_id=READ_ONLY.MY_SQL_CONNECTION_ID)

    # 테이블이 없을 때만 생성
    _hook.run( READ_ONLY.CREATE_CREDIT_USERS )

    for user_id, income, loan_amount in READ_ONLY.DUMMY_USER_DATA_ARRAY:
        _hook.run(
            "INSERT INTO demo_credit_users (user_id, income, loan_amount) "
            "values (%s, %s, %s) "
            "ON DUPLICATE KEY UPDATE income=%s, loan_amount=%s"
            , parameters=(user_id, income, loan_amount, income, loan_amount)
        )

    print("Data insert done!")
    pass

def api_extract():
    _hook = MySqlHook(mysql_conn_id=READ_ONLY.MY_SQL_CONNECTION_ID)

    # 대시보드 -> 관리자 -> 커넥션들 -> mySQL_default에 수정 -> 추가 필드 JSON을 { "cursor": "DictCursor" }로 저장
    _rows = list(_hook.get_records("SELECT user_id, income, loan_amount FROM demo_credit_users LIMIT 3;"))
    print( _rows )

    return _rows

def api_transform( _user_data ):
    _request = Request(
        READ_ONLY.API_SERVER_URL,
        json.dumps(_user_data).encode(READ_ONLY.UTF_8), # 직렬화
        {"Content-Type" : "application/json"},
        method = "POST"
    )

    with urlopen(_request, timeout=10) as _response_data:
        return json.load(_response_data) # 역직렬화

def api_load( _result ):
    # hook -> connection 객체 할당
    _conn = MySqlHook(mysql_conn_id=READ_ONLY.MY_SQL_CONNECTION_ID).get_conn()

    # connection 객체 -> cursor (query 처리 담당) 할당
    try:
        with _conn.cursor() as _cursor:
            sql = (
                "UPDATE demo_credit_users "
                "SET credit_score=%s, grade=%s WHERE user_id=%s"
            )
            params = [
                (_user["credit_score"], _user["grade"], _user["user_id"])
                for _user in _result
            ]
            _cursor.executemany(sql, params)
            _conn.commit()
            
    except Exception as _error:
        _conn.rollback()
        print(f"[ERROR] api_load : {_error}")
        raise

    else:
        print("api_load done!")

    finally:
        _conn.close()
