# 웹 서비스(API) 개발 예제

'''
- 고객 데이터 전달 => 평가 => 응답
- pydantic 라이브러리를 사용하여 구조, 유효성 검사등 자동 제공
    - 요청 데이터 => [{},{},{}]
        [
            {
                "user_id"  : "guest01"      # 고객 id
                "income"   : 50000000       # 소득
                "loan_amt" : 100000000      # 대출 총액 
            }
            ,...
        ]
    - 응답 데이터 => [{},{},{}]
        [
            {
                "user_id"  : "guest01"      # 고객 id
                "credit_score" : 900        # 0점 ~ 1000점
                "grade"    : "A"            # S급, A급, B급, C급, ....
            }
            ,...
        ]
'''

# 1. 패키지 모듈 로드
from fastapi import FastAPI

# 2. 앱 생성 (flask랑 똑같다고 함)
app = FastAPI()

# 3. 라우팅 구성 (특정 URL 요청을 특정 함수가 담당하도록 정의)
@app.get("/")
def home():
    return {"message" : "HOME !"} # response -> dictionary -> 자동 직렬화(JSON)