# Authentication API - Modular Postman Collection

This directory contains a comprehensive, modular Postman collection for testing the News Aggregator Authentication API. The collection is organized into logical modules with proper environment management, automated testing, and error handling.

## 📁 Collection Structure

```
postman/
├── Authentication-API-Modular-Collection.json    # Main modular collection
├── environments/                                 # Environment configurations
│   ├── Development.postman_environment.json     # Local development
│   ├── Production.postman_environment.json      # Production environment
│   └── Testing.postman_environment.json         # Automated testing
├── test-suites/                                 # Specialized test collections
│   └── Authentication-Flow-Tests.json           # Complete flow testing
└── README.md                                    # This documentation
```

## 🏗️ Modular Organization

### 1. 🏥 Health & Info
- **Health Check**: Verify API service status
- **API Information**: Get comprehensive API documentation

### 2. 🔐 Authentication
- **Register New User**: Create new user accounts with validation
- **Login with Username**: Authenticate using username/password
- **Login with Email**: Authenticate using email/password
- **Verify Token**: Validate JWT token status
- **Logout**: Invalidate current session token

### 3. 👤 User Profile Management
- **Get User Profile**: Retrieve complete user information
- **Update User Profile**: Modify user data (email, preferences)
- **Change Password**: Update user password with validation

### 4. ⚙️ User Preferences
- **Get User Preferences**: Retrieve current user preferences
- **Update Language Preference**: Change preferred language
- **Update Category Preferences**: Modify news category interests
- **Update Source Preferences**: Change preferred news sources

### 5. 🔒 Security Features
- **Get User Sessions**: View active user sessions
- **Revoke All Tokens**: Security measure to revoke all user tokens

### 6. 📋 Configuration & Metadata
- **Get Available Categories**: List all valid news categories

### 7. 🚨 Error Handling & Edge Cases
- **Register - Duplicate Username**: Test duplicate user validation
- **Register - Invalid Email**: Test email format validation
- **Register - Weak Password**: Test password strength requirements
- **Login - Invalid Credentials**: Test authentication failure
- **Access Protected Route - No Token**: Test unauthorized access
- **Access Protected Route - Invalid Token**: Test token validation
- **Update Preferences - Invalid Categories**: Test category validation

## 🚀 Usage Instructions

1. **Import the main collection**: `Authentication-API-Modular-Collection.json`
2. **Import environment**: Choose from Development, Production, or Testing
3. **Run individual modules** or the complete test suite
4. **Use Newman** for automated testing: `npm run test:dev`

## 🔒 Security Features

The enhanced collection now includes:
- **Token Blacklisting**: Proper logout with token revocation
- **Security Monitoring**: Suspicious activity detection
- **Session Management**: Track and manage user sessions
- **Enhanced Error Handling**: Better security error responses

---

**Happy Testing! 🚀**