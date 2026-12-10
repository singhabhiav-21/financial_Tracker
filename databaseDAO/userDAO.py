from contextlib import contextmanager

from databaseDAO.sqlConnector import db
import hashlib
import hmac
from datetime import datetime, timedelta

import bcrypt

# bcrypt only uses the first 72 bytes of a password; newer versions raise instead.
BCRYPT_MAX_BYTES = 72

# Rate limiting dictionary (in production, use Redis)
login_attempts = {}

def register(name, email, password):
    with db() as (_, cursor):
        query = "INSERT INTO users(name, email, password) VALUES (%s,%s,%s)"

        namecheck = nameChecker(name)
        emailcheck = isEmail(cursor, email)
        passwordcheck = checkpassword(password)

        # NOW CHECK THE FIRST ELEMENT OF THE TUPLE
        if not emailcheck[0]:
            return emailcheck
        if not passwordcheck[0]:
            return passwordcheck
        if not namecheck[0]:
            return namecheck
        else:
            hashedpw = hashpassword(password)
            cursor.execute(query, (name, email, hashedpw,))

            return True, "User registered successfully."


def isEmail(cursor, email):
    query = "SELECT * FROM users WHERE email = %s"
    cursor.execute(query, (email,))
    if cursor.fetchone() is not None:
        print("This email is already registered. Please use a new email or continue with the current one.")
        return False, "Email already registered"
    else:
        return True, "Email available"


def hashpassword(password):
    return bcrypt.hashpw(password.encode(), bcrypt.gensalt()).decode()


def verify_password(password, stored_pw):
    """Check a password against a stored hash.

    Returns (matches, needs_rehash). Accepts bcrypt hashes and the legacy
    "salt:sha256hex" format; a legacy match should be rehashed with bcrypt.
    """
    if not stored_pw:
        return False, False

    if stored_pw.startswith("$2"):
        pw_bytes = password.encode()
        if len(pw_bytes) > BCRYPT_MAX_BYTES:
            return False, False
        return bcrypt.checkpw(pw_bytes, stored_pw.encode()), False

    if ":" not in stored_pw:
        return False, False
    salt, legacy_hash = stored_pw.split(":", 1)
    candidate = hashlib.sha256((salt + password).encode()).hexdigest()
    matches = hmac.compare_digest(candidate, legacy_hash)
    can_rehash = len(password.encode()) <= BCRYPT_MAX_BYTES
    return matches, matches and can_rehash


def checkpassword(password):
    special = "!#€%&/()=?^*_:;©@£$∞§|[]≈±´~™''æ…‚§¶°"
    lower = "abcdefghijklmnopqrstuvwxyz"
    upper = "ABCDEFGHIJKLMNOPQRSTUVWXYZ"
    num = "1234567890"

    if len(password) < 8:
        print("The password is too short, the password length should be larger than 8.")
        return False, "Password too short"

    if len(password.encode()) > BCRYPT_MAX_BYTES:
        return False, "Password too long"

    if not any(c in special for c in password):
        print("The password does not contain any special symbols e.g. '!#€...'. ")
        return False, "Missing special character"
    if not any(c in lower for c in password):
        print("The password does not contain any small letters e.g. 'abc...'.")
        return False, "Missing lowercase letter"
    if not any(c in upper for c in password):
        print("The password does not contain any capital letters e.g. 'ABC....'. ")
        return False, "Missing uppercase letter"
    if not any(c in num for c in password):
        print("The password does not contain any numbers e.g. '123....'. ")
        return False, "Missing number"
    return True, "Password valid"


def nameChecker(name):
    newname = name.lower().strip()

    if len(newname) < 5:
        print("The name is too short.")
        return False, "Name too short"

    special = "!#€%&/()=?^*_:;©@£$∞§|[]≈±´~™''æ…‚§¶°"
    num = "1234567890"

    if any(c in special for c in newname):
        print("No special characters are allowed.")
        return False, "No special characters allowed"
    if any(c in num for c in newname):
        print("No numbers are allowed in Name.")
        return False, "No numbers allowed"
    return True, "Name valid"


def check_rate_limit(email):
    """Simple rate limiting for login attempts"""
    current_time = datetime.now()

    if email in login_attempts:
        attempts, last_attempt = login_attempts[email]

        if current_time - last_attempt > timedelta(minutes=15):
            login_attempts[email] = (1, current_time)
            return True

        if attempts >= 5:
            print(f"Too many login attempts for {email}. Try again in 15 minutes.")
            return False

        login_attempts[email] = (attempts + 1, current_time)
        return True
    else:
        login_attempts[email] = (1, current_time)
        return True


def reset_rate_limit(key):
    login_attempts.pop(key, None)


def logIn(email, password):
    if "@" not in email:
        print("This is not an email.")
        return False, None

    # Check rate limit BEFORE attempting login
    if not check_rate_limit(email):
        return False, None

    with db() as (conn, cursor):
        query = "SELECT password, user_id FROM users WHERE email = %s"
        cursor.execute(query, (email,))
        row = cursor.fetchone()
        if not row:
            print("The email or password is incorrect!")
            return False, None

        stored_pw, user_id = row
        matches, needs_rehash = verify_password(password, stored_pw)
        if not matches:
            print("The email or password is incorrect")
            return False, None

        if needs_rehash:
            cursor.execute(
                "UPDATE users SET password = %s WHERE user_id = %s",
                (hashpassword(password), user_id),
            )

        print("Login Successful")
        reset_rate_limit(email)
        return True, user_id


def update_userinfo(email=None, name=None, new_email=None):

   with db() as (conn, cursor):
        query = "SELECT user_id FROM users WHERE email = %s"
        cursor.execute(query, (email,))
        row = cursor.fetchone()
        if not row:
            print("The user does not exist")
            return False

        update = []
        value = []

        if name:
            namecheck = nameChecker(name)
            if not namecheck[0]:
                print("invalid name")
                return False
            update.append("name = %s")
            value.append(name)

        if new_email:
            emailcheck = isEmail(cursor, new_email)
            if not emailcheck[0]:
                print("invalid email")
                return False
            update.append("email = %s")
            value.append(new_email)

        value.append(email)
        query = f"UPDATE users SET {', '.join(update)} WHERE email = %s"
        cursor.execute(query, tuple(value))
        print("User information updated successfully.")
        return True


def update_password(user_id, old_password, password, re_password):
    rate_key = f"pwchange:{user_id}"
    if not check_rate_limit(rate_key):
        return False

    with db() as (conn, cursor):
        query = "SELECT password FROM users WHERE user_id = %s"
        cursor.execute(query, (user_id,))
        row = cursor.fetchone()
        if not row:
            print("The user does not exist!")
            return False

        matches, _ = verify_password(old_password, row[0])
        if not matches:
            print("The password is incorrect!")
            return False

        reset_rate_limit(rate_key)

        if not checkpassword(password)[0]:
            return False
        if password != re_password:
            print("The password input does not match the given password")
            return False

        query = "UPDATE users SET password = %s WHERE user_id = %s"
        cursor.execute(query, (hashpassword(password), user_id))
        print("The password has been successfully changed!")
        return True
