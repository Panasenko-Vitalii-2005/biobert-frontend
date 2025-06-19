from your_module import get_jwt_token

def test_get_jwt():
    jwt = get_jwt_token(user_id=123456)
    assert jwt is not None
    assert isinstance(jwt, str)