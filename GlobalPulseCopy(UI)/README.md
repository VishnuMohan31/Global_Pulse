<<<<<<< HEAD
# Global Pulse - Database Integration Setup

## Prerequisites
- Node.js (v14 or higher)
- MySQL Server
- npm or yarn

## Installation Steps

### 1. Install Dependencies
```bash
npm install
```

### 2. Configure Environment Variables
Edit the `.env` file with your MySQL credentials:
```
DB_HOST=localhost
DB_USER=root
DB_PASSWORD=your_mysql_password
DB_NAME=globalpulse_db
DB_PORT=3306
JWT_SECRET=your_super_secret_jwt_key_change_this_in_production
PORT=3000
```

### 3. Make sure your MySQL database is created
```sql
CREATE DATABASE globalpulse_db;
```

### 4. Start the Server
```bash
# Development mode (with auto-restart)
npm run dev

# Production mode
npm start
```

### 5. Access the Application
- Frontend: http://localhost:3000
- API: http://localhost:3000/api

## API Endpoints

### Authentication
- `POST /api/auth/register` - Register new user
- `POST /api/auth/login` - Login user

### Request Examples

#### Registration
```json
POST /api/auth/register
{
  "fullName": "John Doe",
  "email": "john@example.com",
  "password": "Password123",
  "confirmPassword": "Password123",
  "agreeToTerms": true
}
```

#### Login
```json
POST /api/auth/login
{
  "email": "john@example.com",
  "password": "Password123"
}
```

## Security Features
- Password hashing with bcrypt
- JWT token authentication
- Input validation and sanitization
- SQL injection prevention
- CORS enabled

## File Structure
```
├── config/
│   └── database.js          # Database configuration
├── controllers/
│   └── authController.js    # Authentication logic
├── middleware/
│   └── validation.js        # Input validation
├── routes/
│   └── auth.js             # Authentication routes
├── css/                    # Frontend styles
├── js/                     # Frontend JavaScript
├── server.js              # Main server file
├── package.json           # Dependencies
└── .env                   # Environment variables
```
=======
# commercialprojects
commercialprojects
>>>>>>> 64d2a03b072d33dd2fad10b766cad47676326821
