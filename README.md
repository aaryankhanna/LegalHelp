# Legal Assistant Backend

Django backend for phone OTP login and synced advocate data.

## Run locally

```bash
cd backend
python3 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
python manage.py makemigrations
python manage.py migrate
python manage.py runserver 127.0.0.1:8000
```

## Auth flow

Request OTP:

```bash
curl -X POST http://127.0.0.1:8000/api/auth/request-otp/ \
  -H "Content-Type: application/json" \
  -d '{"phone":"+919999999999"}'
```

Verify OTP:

```bash
curl -X POST http://127.0.0.1:8000/api/auth/verify-otp/ \
  -H "Content-Type: application/json" \
  -d '{"phone":"+919999999999","otp":"123456","name":"Advocate Name"}'
```

In development the OTP response includes `dev_otp`. Replace that with an SMS
provider before production.

## Saved cases

Use the returned token:

```bash
curl http://127.0.0.1:8000/api/cases/saved/ \
  -H "Authorization: Token YOUR_TOKEN"
```
