# API Documentation

## 🔗 Base Information

- **Base URL**: `http://localhost:8000/api/v1`
- **Content-Type**: `application/json`
- **Interactive Docs**: `http://localhost:8000/docs`

---

## 🔐 Authentication

All protected endpoints require a JWT token:

```http
Authorization: Bearer <your_access_token>
```

### Get Tokens

1. Register or login to receive `access_token` and `refresh_token`
2. Use `access_token` for API calls
3. Use `refresh_token` to get new `access_token`

---

## 📡 Endpoints

### Authentication

#### Register

```http
POST /auth/register
```

**Body:**

```json
{
  "session_id": "string",
  "email": "user@example.com",
  "password": "securePassword123"
}
```

**Response:**

```json
{
  "message": "Registration completed successfully",
  "user": {
    "id": "uuid",
    "email": "user@example.com",
    "full_name": "John Doe",
    "is_verified": true
  },
  "access_token": "eyJhbGciOiJIUzI1NiIs...",
  "refresh_token": "eyJhbGciOiJIUzI1NiIs..."
}
```

#### Login

```http
POST /auth/login
```

**Body:**

```json
{
  "email": "user@example.com",
  "password": "securePassword123"
}
```

**Response:**

```json
{
  "message": "Login successful",
  "user": { "..." },
  "access_token": "eyJhbGciOiJIUzI1NiIs...",
  "refresh_token": "eyJhbGciOiJIUzI1NiIs..."
}
```

#### Forgot Password

```http
POST /auth/forgot-password
```

**Body:**

```json
{
  "email": "user@example.com"
}
```

**Response:**

```json
{
  "message": "If an account with this email exists, a verification code has been sent."
}
```

#### Reset Password

```http
POST /auth/reset-password
```

**Body:**

```json
{
  "email": "user@example.com",
  "verification_code": "123456",
  "new_password": "newSecurePassword123"
}
```

**Response:**

```json
{
  "message": "Password has been reset successfully"
}
```

#### Refresh Token

```http
POST /auth/refresh-token
```

**Body:**

```json
{
  "refresh_token": "eyJhbGciOiJIUzI1NiIs..."
}
```

**Response:**

```json
{
  "access_token": "eyJhbGciOiJIUzI1NiIs..."
}
```

### Plaid

#### Create Link Token

```http
POST /plaid/create-link-token
```

**Body:**

```json
{
  "user_id": "string (optional)"
}
```

**Response:**

```json
{
  "link_token": "link-sandbox-1c9b6e8b-1234-4567-89ab-abcdef123456"
}
```

#### Exchange Token

```http
POST /plaid/exchange-token
```

**Body:**

```json
{
  "public_token": "public-sandbox-49e4db27-8c38-4296-97fa-6850b98ed320"
}
```

**Response:**

```json
{
  "message": "Successfully connected Example Bank",
  "session_id": "5e039b2d-1d36-4961-b7a1-625cc0ef7530",
  "user_identity": {
    "full_name": "Test User",
    "email": "test@example.com"
  }
}
```

### System

#### Health Check

```http
GET /health
```

**Response:**

```json
{
  "status": "healthy"
}
```

---

## ⚠️ Error Responses

All errors return this format:

```json
{
  "detail": "Error description"
}
```

### Common Status Codes

| Code  | Description      |
| ----- | ---------------- |
| `200` | Success          |
| `400` | Bad Request      |
| `401` | Unauthorized     |
| `404` | Not Found        |
| `422` | Validation Error |
| `500` | Server Error     |

### Error Examples

**Validation Error:**

```json
{
  "detail": "Invalid public token format"
}
```

**Authentication Error:**

```json
{
  "detail": "Invalid email or password"
}
```

**Token Expired:**

```json
{
  "detail": "Token has expired"
}
```

---

## 🧪 Testing with cURL

### Register

```bash
curl -X POST "http://localhost:8000/api/v1/auth/register" \
  -H "Content-Type: application/json" \
  -d '{
    "session_id": "abc123",
    "email": "user@example.com",
    "password": "securePassword123"
  }'
```

### Login

```bash
curl -X POST "http://localhost:8000/api/v1/auth/login" \
  -H "Content-Type: application/json" \
  -d '{
    "email": "user@example.com",
    "password": "securePassword123"
  }'
```

### Forgot Password

```bash
curl -X POST "http://localhost:8000/api/v1/auth/forgot-password" \
  -H "Content-Type: application/json" \
  -d '{
    "email": "user@example.com"
  }'
```

### Reset Password

```bash
curl -X POST "http://localhost:8000/api/v1/auth/reset-password" \
  -H "Content-Type: application/json" \
  -d '{
    "email": "user@example.com",
    "verification_code": "123456",
    "new_password": "newSecurePassword123"
  }'
```

### Refresh Token

```bash
curl -X POST "http://localhost:8000/api/v1/auth/refresh-token" \
  -H "Content-Type: application/json" \
  -d '{
    "refresh_token": "eyJhbGciOiJIUzI1NiIs..."
  }'
```

### Create Link Token

```bash
curl -X POST http://localhost:8000/api/v1/plaid/create-link-token \
  -H "Content-Type: application/json" \
  -d '{"user_id": "a2d2ce4e-e887-4ab6-b881-a2ced58062f3"}'
```

### Exchange Token

```bash
curl -X POST http://localhost:8000/api/v1/plaid/exchange-token \
  -H "Content-Type: application/json" \
  -d '{"public_token": "public-sandbox-49e4db27-8c38-4296-97fa-6850b98ed320"}'
```

### Health Check

```bash
curl -X GET "http://localhost:8000/health"
```

---

## 📋 Data Models

### User Object

```json
{
  "id": "string (uuid)",
  "email": "string",
  "full_name": "string",
  "is_verified": "boolean",
  "onboarding_completed": "boolean",
  "total_banks": "integer",
  "created_at": "string (datetime)"
}
```

---

## 🔄 Typical Flow

1. **Register** → Register User + Get tokens
2. **Login** → Get fresh tokens
3. **Use access_token** → Make API calls
4. **Token expires** → Use refresh_token
5. **Forgot password** → Get verification code via email
6. **Reset password** → Use code + new password

---

## 📞 Support

- **Interactive Docs**: `/docs`
- **Health Check**: `/health`
- **Issues**: Check server logs for detailed errors

---
