# 📮 Postman Collection Import Guide

## 🚀 Quick Import Instructions

### Step 1: Import Collection
1. Open Postman
2. Click **"Import"** button (top left)
3. Click **"Upload Files"**
4. Select `Authentication_API_Postman_Collection.json`
5. Click **"Import"**

### Step 2: Import Environment (Optional)
1. Click **"Import"** button again
2. Select `Authentication_API_Environment.json`
3. Click **"Import"**
4. Select the environment from dropdown (top right)

## 📋 Collection Structure

### **1. Health & Info**
- ✅ Health Check
- ✅ API Information  
- ✅ Get Categories

### **2. Authentication**
- ✅ Register User
- ✅ Login User
- ✅ Verify Token

### **3. User Profile**
- ✅ Get User Profile
- ✅ Update User Profile

### **4. User Preferences**
- ✅ Get User Preferences
- ✅ Update User Preferences

### **5. Error Testing**
- ✅ Invalid Login Credentials
- ✅ Access Protected Route Without Token
- ✅ Access Protected Route With Invalid Token
- ✅ Register Duplicate Username

### **6. Logout**
- ✅ User Logout

## 🎯 How to Use

### **Automatic Testing (Recommended)**
1. **Run Collection**: Click "Run Collection" button
2. **Select All**: Check all requests
3. **Run**: Click "Run Authentication API"
4. **View Results**: See all tests pass/fail

### **Manual Testing**
1. **Start with Health Check**: Verify API is running
2. **Register User**: Creates account and saves JWT token
3. **Login User**: Gets fresh JWT token
4. **Test Protected Routes**: Uses saved JWT token automatically
5. **Logout**: Invalidates JWT token

## 🔧 Environment Variables

The collection uses these variables (automatically managed):

| Variable | Description | Example |
|----------|-------------|---------|
| `base_url` | API base URL | `http://localhost:5000` |
| `test_username` | Test username | `postman_test_user` |
| `test_email` | Test email | `postman@example.com` |
| `test_password` | Test password | `PostmanTest123` |
| `jwt_token` | JWT token (auto-saved) | `eyJ0eXAiOiJKV1Q...` |

## ✅ Test Automation

Each request includes automatic tests that verify:
- ✅ **Status Codes**: Correct HTTP response codes
- ✅ **Response Structure**: Required fields present
- ✅ **Token Management**: JWT tokens saved/used automatically
- ✅ **Error Handling**: Proper error responses

## 🎉 Expected Results

When you run the full collection, you should see:
- ✅ **11 requests** executed
- ✅ **25+ tests** passed
- ✅ **0 failures** (if API is working correctly)

## 🔧 Troubleshooting

### Collection Import Issues
- Make sure Postman is updated to latest version
- Try importing as "Link" instead of "File"
- Check file permissions

### API Connection Issues
- Ensure API is running: `python run.py`
- Check base_url is correct: `http://localhost:5000`
- Verify port 5000 is not blocked

### Test Failures
- Check API logs for errors
- Verify MySQL database is running
- Try running individual requests manually

## 📊 Test Coverage

The collection tests:
- ✅ **API Health**: Server running and responding
- ✅ **Authentication**: Registration, login, logout
- ✅ **Authorization**: JWT token validation
- ✅ **CRUD Operations**: Profile and preferences management
- ✅ **Error Handling**: Invalid inputs and unauthorized access
- ✅ **Security**: Token expiration and validation

---

## 🎯 Ready to Test!

1. **Import**: `Authentication_API_Postman_Collection.json`
2. **Start API**: `python run.py`
3. **Run Collection**: Click "Run Collection" in Postman
4. **View Results**: All tests should pass ✅

Your authentication API is now fully testable in Postman! 🚀