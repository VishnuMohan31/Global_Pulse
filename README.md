# 🌍 Global Pulse - News Aggregation Platform

A modern, responsive news aggregation platform that provides personalized news experiences to users worldwide.

## 🚀 Features

### ✅ Authentication System
- **User Registration** with validation
- **Secure Login** with JWT tokens
- **Password Protection** with bcrypt hashing
- **Session Management** with token verification

### ✅ User Dashboard
- **Personalized Dashboard** with user profile
- **News Preferences** management
- **Language Selection** (10+ languages supported)
- **Category Filtering** (Technology, Business, Sports, etc.)
- **Source Preferences** with popular sources quick-add

### ✅ Advanced Features
- **Responsive Design** for all devices
- **Professional UI/UX** with modern styling
- **Real-time Updates** via API integration
- **Security Features** (session monitoring, token blacklisting)

## 🛠️ Technology Stack

### Frontend
- **HTML5** - Semantic markup
- **CSS3** - Modern styling with Flexbox/Grid
- **JavaScript (ES6+)** - Interactive functionality
- **Font Awesome** - Icons and visual elements

### Backend
- **Python Flask** - Web framework
- **SQLAlchemy** - Database ORM
- **MySQL** - Database system
- **JWT** - Authentication tokens
- **bcrypt** - Password hashing

## 📁 Project Structure

```
Global_Pulse/
├── authentication_api/          # Flask API backend
│   ├── core/                   # Core application files
│   │   ├── app.py             # Flask application
│   │   ├── routes.py          # API endpoints
│   │   ├── models.py          # Database models
│   │   ├── config.py          # Configuration
│   │   └── utils.py           # Utility functions
│   ├── security/              # Security modules
│   ├── tests/                 # Test suite
│   └── requirements.txt       # Python dependencies
├── css/                       # Stylesheets
├── js/                        # JavaScript files
├── index.html                 # Login page
├── create-account.html        # Registration page
├── dashboard.html             # Main dashboard
└── blog-detail.html          # News detail page
```

## 🚀 Quick Start

### Prerequisites
- Python 3.7+
- MySQL Server
- Modern web browser

### Installation

1. **Clone the repository**
   ```bash
   git clone <repository-url>
   cd Global_Pulse
   ```

2. **Install Python dependencies**
   ```bash
   cd authentication_api
   pip install -r requirements.txt
   pip install mysql-connector-python
   ```

3. **Configure database**
   - Update `authentication_api/.env` with your MySQL credentials
   - Ensure MySQL server is running

4. **Start the Flask API**
   ```bash
   cd authentication_api
   python run.py
   ```

5. **Start the frontend server**
   ```bash
   # In project root directory
   python -m http.server 8000
   ```

6. **Access the application**
   - Open browser to `http://localhost:8000`
   - API available at `http://localhost:5000`

## 🔧 Configuration

### Database Setup
Update `authentication_api/.env`:
```env
DB_HOST=localhost
DB_USER=root
DB_PASSWORD=your_mysql_password
DB_NAME=news_auth_db
JWT_SECRET_KEY=your_secret_key
```

### API Endpoints
- `POST /api/register` - User registration
- `POST /api/login` - User login
- `GET /api/user/profile` - Get user profile
- `PUT /api/user/update` - Update user profile
- `GET/PUT /api/user/preferences` - Manage preferences
- `GET /api/user/sessions` - Active sessions
- `POST /api/logout` - User logout

## 🧪 Testing

The project includes comprehensive testing:
```bash
cd authentication_api
python tests/test_runner.py
```

## 🔒 Security Features

- **JWT Token Authentication**
- **Password Hashing** with bcrypt
- **Session Monitoring**
- **Token Blacklisting**
- **Input Validation**
- **SQL Injection Protection**
- **CORS Support**

## 🌟 User Experience

- **Responsive Design** - Works on all devices
- **Intuitive Interface** - Easy to navigate
- **Fast Performance** - Optimized loading
- **Professional Styling** - Modern UI/UX
- **Accessibility** - WCAG compliant

## 📱 Supported Features

### Languages
🇺🇸 English | 🇪🇸 Spanish | 🇫🇷 French | 🇩🇪 German | 🇮🇹 Italian | 🇵🇹 Portuguese | 🇷🇺 Russian | 🇨🇳 Chinese | 🇯🇵 Japanese | 🇸🇦 Arabic

### News Categories
📰 General | 💻 Technology | 📈 Business | ⚽ Sports | 🎬 Entertainment | ❤️ Health | 🔬 Science | 🏛️ Politics | 🌍 World

## 🤝 Contributing

This is a professional news aggregation platform. For contributions:
1. Fork the repository
2. Create a feature branch
3. Make your changes
4. Test thoroughly
5. Submit a pull request

## 📄 License

This project is proprietary software developed for Global Pulse.

## 👥 Team

Developed with care for providing the best news aggregation experience.

---

**🌟 Global Pulse - Empowering voices worldwide through digital storytelling and community connection.**