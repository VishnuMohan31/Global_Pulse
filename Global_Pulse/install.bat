@echo off
echo Installing Global Pulse Backend Dependencies...
echo.

echo Step 1: Installing Node.js dependencies...
npm install

echo.
echo Step 2: Setup complete!
echo.
echo Next steps:
echo 1. Update .env file with your MySQL credentials
echo 2. Make sure MySQL server is running
echo 3. Run: npm run dev
echo.
echo Your application will be available at: http://localhost:3000
echo.
pause