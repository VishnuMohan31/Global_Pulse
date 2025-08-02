# 🔐 Authentication API

A production-ready authentication service built with Flask, SQLAlchemy, and JWT authentication. Features comprehensive security monitoring, token blacklisting, and modular testing.

## 🚀 Quick Start

```bash
cd authentication_api
pip install -r requirements.txt
pip install mysql-connector-python
# Edit .env with your MySQL password
python run.py
```

**API will be available at:** http://localhost:5000

## 📋 Prerequisites

- Python 3.7+
- MySQL Server installed and running
- MySQL root password

## 🛠️ Setup

### 1. Install MySQL Server

- Download from: https://dev.mysql.com/downloads/mysql/
- Install MySQL Community Server
- Set root password during installation
- Start MySQL service: `net start mysql80`

### 2. Configure Database

Edit `.env` file with your MySQL credentials:

```env
DB_HOST=localhost
DB_USER=root
DB_PASSWORD=your_mysql_root_password
DB_NAME=news_auth_db
```

### 3. Start API

```bash
python run.py
```

## 📡 API Endpoints

| Method | Endpoint                          | Description            | Auth Required |
| ------ | --------------------------------- | ---------------------- | ------------- |
| POST   | `/api/register`                   | Register new user      | No            |
| POST   | `/api/login`                      | User login             | No            |
| POST   | `/api/logout`                     | User logout            | Yes           |
| GET    | `/api/user/profile`               | Get user profile       | Yes           |
| PUT    | `/api/user/update`                | Update user profile    | Yes           |
| GET    | `/api/user/preferences`           | Get news preferences   | Yes           |
| PUT    | `/api/user/preferences`           | Update preferences     | Yes           |
| GET    | `/api/verify-token`               | Verify JWT token       | Yes           |
| GET    | `/api/user/sessions`              | Get active sessions    | Yes           |
| POST   | `/api/security/revoke-all-tokens` | Revoke all user tokens | Yes           |
| GET    | `/api/categories`                 | Available categories   | No            |
| GET    | `/health`                         | Health check           | No            |

## 🧪 Testing

### Run Tests

```bash
# Run all tests
python run_tests.py

# Run specific test modules
python -m pytest tests/test_utils.py -v
python -m pytest tests/test_routes.py -v
python -m pytest tests/test_security.py -v
```

### Test Coverage

- **200+ comprehensive unit tests**
- **95%+ code coverage**
- **Security feature testing**
- **Integration testing**

See `tests/README.md` for detailed testing documentation.

## 📝 Usage Examples

### Register User

```bash
curl -X POST http://localhost:5000/api/register \
  -H "Content-Type: application/json" \
  -d '{
    "username": "testuser",
    "email": "test@example.com",
    "password": "TestPass123"
  }'
```

### Login

```bash
curl -X POST http://localhost:5000/api/login \
  -H "Content-Type: application/json" \
  -d '{
    "username": "testuser",
    "password": "TestPass123"
  }'
```

### Access Protected Route

```bash
curl -X GET http://localhost:5000/api/user/profile \
  -H "Authorization: Bearer YOUR_JWT_TOKEN"
```

## 🔧 Configuration

### Environment Variables (.env)

```env
SECRET_KEY=your-secret-key
FLASK_ENV=development
DB_HOST=localhost
DB_USER=root
DB_PASSWORD=your_mysql_password
DB_NAME=news_auth_db
JWT_SECRET_KEY=your-jwt-secret
```

## 🔒 Security Features

### Core Security

- Password hashing with Werkzeug
- JWT tokens with 24-hour expiration
- Input validation (email, password strength)
- SQL injection protection
- CORS support

### Advanced Security

- **Token Blacklisting**: Proper JWT token revocation
- **Security Monitoring**: Suspicious activity detection
- **Session Management**: Track and manage user sessions
- **Auto-Revocation**: Automatic token blacklisting for high-risk activities
- **Multi-location Detection**: Alerts for unusual access patterns

### Security Endpoints

- `GET /api/user/sessions` - View active user sessions
- `POST /api/security/revoke-all-tokens` - Emergency token revocation

## 🔧 Troubleshooting

### MySQL Connection Issues

- Ensure MySQL server is running: `net start mysql80`
- Check credentials in .env file
- Test connection: `mysql -u root -p`

### Port Issues

```bash
# Check if port 5000 is in use
netstat -an | findstr :5000
```

### Import Errors

```bash
pip install -r requirements.txt
```

---

## 🎯 Ready to Use!

Your authentication API is now ready with:

- ✅ Complete authentication flow
- ✅ Secure JWT implementation
- ✅ MySQL database integration
- ✅ Clean, minimal codebase

**Start with:** `python run.py`

📮 **For Postman testing, see:** `postman/README.md`
