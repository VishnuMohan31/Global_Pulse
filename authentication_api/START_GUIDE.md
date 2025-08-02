# 🚀 Authentication API - Quick Start & Postman Testing

## 📋 Prerequisites
- Python 3.7+
- MySQL Server running
- Postman installed

## 🚀 How to Run the Authentication API

### Step 1: Install Dependencies
```bash
cd authentication_api
pip install -r requirements.txt
pip install mysql-connector-python
```

### Step 2: Configure Database
Edit `.env` file with your MySQL password:
```env
DB_PASSWORD=your_mysql_root_password_here
```

### Step 3: Start the API
```bash
python run.py
```

**Expected Output:**
```
🚀 Starting Authentication API...
🗄️  Setting up MySQL database...
✅ MySQL database 'news_auth_db' is ready
🗄️  Using MySQL database: news_auth_db
✅ Database tables created successfully
📍 API available at: http://localhost:5000
📋 API info: http://localhost:5000/api/info
❤️  Health check: http://localhost:5000/health
```

### Step 4: Test API
```bash
python test.py
```

---

## 📮 Postman Testing Guide

### Base URL
```
http://localhost:5000
```

### 1. Health Check
**Method:** `GET`  
**URL:** `http://localhost:5000/health`  
**Headers:** None  

**Expected Response:**
```json
{
    "status": "healthy",
    "service": "authentication-api",
    "version": "1.0.0"
}
```

---

### 2. API Information
**Method:** `GET`  
**URL:** `http://localhost:5000/api/info`  
**Headers:** None  

**Expected Response:**
```json
{
    "service": "News Aggregator Authentication API",
    "version": "1.0.0",
    "environment": "development",
    "endpoints": {
        "auth": {
            "register": "POST /api/register",
            "login": "POST /api/login",
            "logout": "POST /api/logout",
            ...
        }
    }
}
```

---

### 3. User Registration
**Method:** `POST`  
**URL:** `http://localhost:5000/api/register`  
**Headers:**
```
Content-Type: application/json
```

**Body (JSON):**
```json
{
    "username": "johndoe",
    "email": "john@example.com",
    "password": "SecurePass123",
    "preferred_categories": "technology,business,sports",
    "preferred_language": "en"
}
```

**Expected Response (201 Created):**
```json
{
    "message": "User registered successfully",
    "token": "eyJ0eXAiOiJKV1QiLCJhbGciOiJIUzI1NiJ9...",
    "user": {
        "id": 1,
        "username": "johndoe",
        "email": "john@example.com",
        "preferred_language": "en",
        "preferred_categories": ["technology", "business", "sports"],
        "is_active": true,
        "created_at": "2025-07-29T10:30:00"
    }
}
```

**⚠️ Save the `token` from the response - you'll need it for protected routes!**

---

### 4. User Login
**Method:** `POST`  
**URL:** `http://localhost:5000/api/login`  
**Headers:**
```
Content-Type: application/json
```

**Body (JSON):**
```json
{
    "username": "johndoe",
    "password": "SecurePass123"
}
```

**Expected Response (200 OK):**
```json
{
    "message": "Login successful",
    "token": "eyJ0eXAiOiJKV1QiLCJhbGciOiJIUzI1NiJ9...",
    "user": {
        "id": 1,
        "username": "johndoe",
        "email": "john@example.com",
        "last_login": "2025-07-29T10:35:00"
    }
}
```

**⚠️ Copy the new `token` for subsequent requests!**

---

### 5. Get User Profile (Protected Route)
**Method:** `GET`  
**URL:** `http://localhost:5000/api/user/profile`  
**Headers:**
```
Authorization: Bearer YOUR_JWT_TOKEN_HERE
Content-Type: application/json
```

**Expected Response (200 OK):**
```json
{
    "user": {
        "id": 1,
        "username": "johndoe",
        "email": "john@example.com",
        "preferred_language": "en",
        "preferred_categories": ["technology", "business", "sports"],
        "preferred_sources": [],
        "is_active": true,
        "created_at": "2025-07-29T10:30:00",
        "last_login": "2025-07-29T10:35:00"
    }
}
```

---

### 6. Update User Profile
**Method:** `PUT`  
**URL:** `http://localhost:5000/api/user/update`  
**Headers:**
```
Authorization: Bearer YOUR_JWT_TOKEN_HERE
Content-Type: application/json
```

**Body (JSON):**
```json
{
    "email": "newemail@example.com",
    "preferred_categories": "technology,health,science",
    "preferred_language": "en"
}
```

**Expected Response (200 OK):**
```json
{
    "message": "Profile updated successfully",
    "user": {
        "id": 1,
        "username": "johndoe",
        "email": "newemail@example.com",
        "preferred_categories": ["technology", "health", "science"]
    }
}
```

---

### 7. Get User Preferences
**Method:** `GET`  
**URL:** `http://localhost:5000/api/user/preferences`  
**Headers:**
```
Authorization: Bearer YOUR_JWT_TOKEN_HERE
Content-Type: application/json
```

**Expected Response (200 OK):**
```json
{
    "preferences": {
        "language": "en",
        "categories": ["technology", "health", "science"],
        "sources": []
    }
}
```

---

### 8. Update User Preferences
**Method:** `PUT`  
**URL:** `http://localhost:5000/api/user/preferences`  
**Headers:**
```
Authorization: Bearer YOUR_JWT_TOKEN_HERE
Content-Type: application/json
```

**Body (JSON):**
```json
{
    "language": "en",
    "categories": ["technology", "business", "sports", "health"],
    "sources": ["bbc", "reuters", "cnn"]
}
```

**Expected Response (200 OK):**
```json
{
    "message": "Preferences updated successfully",
    "preferences": {
        "language": "en",
        "categories": ["technology", "business", "sports", "health"],
        "sources": ["bbc", "reuters", "cnn"]
    }
}
```

---

### 9. Verify JWT Token
**Method:** `GET`  
**URL:** `http://localhost:5000/api/verify-token`  
**Headers:**
```
Authorization: Bearer YOUR_JWT_TOKEN_HERE
Content-Type: application/json
```

**Expected Response (200 OK):**
```json
{
    "valid": true,
    "user_id": 1,
    "username": "johndoe"
}
```

---

### 10. Get Available Categories
**Method:** `GET`  
**URL:** `http://localhost:5000/api/categories`  
**Headers:** None

**Expected Response (200 OK):**
```json
{
    "categories": [
        "general",
        "business",
        "entertainment",
        "health",
        "science",
        "sports",
        "technology",
        "politics",
        "world",
        "national",
        "local",
        "breaking"
    ]
}
```

---

### 11. User Logout
**Method:** `POST`  
**URL:** `http://localhost:5000/api/logout`  
**Headers:**
```
Authorization: Bearer YOUR_JWT_TOKEN_HERE
Content-Type: application/json
```

**Expected Response (200 OK):**
```json
{
    "message": "Logged out successfully"
}
```

**⚠️ After logout, the token becomes invalid!**

---

## 🧪 Error Testing

### Invalid Credentials
**Method:** `POST`  
**URL:** `http://localhost:5000/api/login`  
**Body:**
```json
{
    "username": "wronguser",
    "password": "wrongpass"
}
```

**Expected Response (401 Unauthorized):**
```json
{
    "error": "Invalid credentials"
}
```

### Missing Token
**Method:** `GET`  
**URL:** `http://localhost:5000/api/user/profile`  
**Headers:** None (no Authorization header)

**Expected Response (401 Unauthorized):**
```json
{
    "error": "Token is missing"
}
```

### Invalid Token
**Method:** `GET`  
**URL:** `http://localhost:5000/api/user/profile`  
**Headers:**
```
Authorization: Bearer invalid_token_here
```

**Expected Response (401 Unauthorized):**
```json
{
    "error": "Token is invalid or expired"
}
```

---

## 🎯 Postman Collection Setup

### Create New Collection
1. Open Postman
2. Click "New" → "Collection"
3. Name it "Authentication API"
4. Add all the requests above

### Environment Variables
Create environment variables in Postman:
- `base_url`: `http://localhost:5000`
- `jwt_token`: (set this after login)

### Using Variables
- URL: `{{base_url}}/api/login`
- Authorization: `Bearer {{jwt_token}}`

---

## 🔧 Troubleshooting

### API Not Starting
- Check if MySQL is running: `net start mysql80`
- Verify .env password is correct
- Check port 5000 is available

### 401 Unauthorized
- Check if token is included in Authorization header
- Verify token format: `Bearer <token>`
- Token expires in 24 hours

### 409 Conflict
- Username or email already exists
- Try different username/email

---

## 🎉 Success!

Your authentication API is now ready for testing in Postman! 

**Quick Test Sequence:**
1. Health Check → Register User → Login → Get Profile → Logout

**API Base URL:** `http://localhost:5000`