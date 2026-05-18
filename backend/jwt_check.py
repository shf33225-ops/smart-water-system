from jose import jwt
import sys

sys.stdout = open('jwt_check.log', 'w', encoding='utf-8')
sys.stderr = open('jwt_check.log', 'a', encoding='utf-8')

token = "eyJhbGciOiJIUzI1NiIsInR5cCI6IkpXVCJ9.eyJzdWIiOjEsImV4cCI6MTc3NjE2Nzk4NX0.g_E_bTHnx1umKS5u8YItghaEsKaHbHXi3TowXemqvw"
SECRET_KEY = "09d25e094faa6ca2556c818166b7a9563b93f7099f6f0f4caa6cf63b88e8d3e7"
ALGORITHM = "HS256"

try:
    payload = jwt.decode(token, SECRET_KEY, algorithms=[ALGORITHM])
    print(f"Decoded: {payload}")
    print(f"sub type: {type(payload.get('sub'))}")
    print(f"sub value: {payload.get('sub')}")
except Exception as e:
    print(f"Error: {e}")
    import traceback
    traceback.print_exc()
