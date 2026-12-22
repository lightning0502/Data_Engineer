# 웹 서비스(API) 개발 예제

# 패키지 모듈 로드
from fastapi import FastAPI
from pydantic import BaseModel, Field # 정합성? 데이터 체크? 요청 및 응답 시 데이터 구조를 정의하는 super class -> 상속받기 필수
from typing import List # 요청/응답 데이터 구조의 타입
import random

# 앱 생성 (flask랑 똑같다고 함)
app = FastAPI()

# 요청 / 응답 데이터 구조 정의
'''
- 고객 데이터 전달 => 평가 => 응답
- pydantic 라이브러리를 사용하여 구조, 유효성 검사등 자동 제공
'''
class Request_Data(BaseModel):
    # - 요청 데이터 => [{},{},{}]
    # [
    #     {
    #         "user_id"  : "guest01"      # 고객 id
    #         "income"   : 50000000       # 소득
    #         "loan_amount" : 100000000      # 대출 총액 
    #     }
    #     ,...
    # ]
    user_id : str
    income : int = Field(ge=0, description="연소득 (원)")
    loan_amount : int = Field(ge=0, description="대출 총액 (원)")
    pass

class Response_Data(BaseModel):
    # - 응답 데이터 => [{},{},{}]
    # [
    #     {
    #         "user_id"  : "guest01"      # 고객 id
    #         "credit_score" : 900        # 0점 ~ 1000점
    #         "grade"    : "A"            # S급, A급, B급, C급, ....
    #     }
    #     ,...
    # ]
    user_id : str
    credit_score : int = Field(ge=0, description="0점 ~ 1000점")
    grade : str = Field(description="S급 ~ F급")
    pass

# 라우팅 구성 (특정 URL 요청을 특정 함수가 담당하도록 정의)
@app.get("/")
def home():
    return {"message" : "AI 신용평가 서비스"} # response -> dictionary -> 자동 직렬화(JSON)

GRADE_ARRAY = ["S", "A", "B", "C", "D", "E", "F"]

# 응답 구조, URL, method 정의
@app.post("/predict", response_model=List[Response_Data])
def predict( _user_list : List[Request_Data] ): # 요청 구조 정의
    # 평가 결과를 담을 그릇 준비
    _result_data : List[Response_Data] = []

    # 고객 정보 하나씩 꺼내서 평가 -> 반복 체크
    ''' 가상 공식
        credit_score = min( 난수(0, 600) + ((소득//1000) * 10), 1000 )
    '''
    for _user in _user_list:
        _result_data.append(
            Response_Data(
                user_id = _user.user_id,
                credit_score = min(random.randint(0, 800) + ((_user.income // 10_000_000) * 10), 1000),
                grade = random.choice(GRADE_ARRAY)
            )
        )

    # FastAPI가 반환된 객체 리스트를 JSON으로 직렬화
    return _result_data