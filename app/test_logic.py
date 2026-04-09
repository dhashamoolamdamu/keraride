from app.core.security import get_password_hash, verify_password, create_access_token
from app.core.config import settings
from jose import jwt
from datetime import timedelta

def test_security_logic():
    print("--- Testing Security Logic ---")
    
    # 1. Test Hashing
    password = "SuperSecurePassword123!"
    hashed = get_password_hash(password)
    print(f"Password: {password}")
    print(f"Hashed: {hashed[:20]}...")
    
    assert verify_password(password, hashed) is True
    assert verify_password("wrong_password", hashed) is False
    print("✅ Password hashing and verification working.")

    # 2. Test JWT Token Creation
    user_data = {"sub": "123", "role": "rider"}
    token = create_access_token(user_data)
    print(f"Generated Token: {token[:20]}...")
    
    decoded = jwt.decode(token, settings.SECRET_KEY, algorithms=[settings.ALGORITHM])
    assert decoded["sub"] == "123"
    assert decoded["role"] == "rider"
    assert "exp" in decoded
    print("✅ JWT creation and decoding working.")

    print("\n--- All Logic Tests Passed ---")

if __name__ == "__main__":
    try:
        test_security_logic()
    except Exception as e:
        print(f"❌ Test failed: {e}")
