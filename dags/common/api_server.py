# SQL, API Server 통신 등 필요한 모듈 제공

import json
import os
from urllib.request import Request, urlopen
from airflow.providers.mysql.hooks.mysql import MySqlHook


def init():
    pass

def extract():
    pass

def transform( _user_data ):
    pass

def load( _result ):
    pass