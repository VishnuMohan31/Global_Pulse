#!/usr/bin/env python3
"""
Simple test runner for authentication API
"""

import subprocess
import sys
import os

def main():
    """Run tests using the test runner"""
    
    print("🧪 Authentication API Test Suite")
    print("=" * 40)
    
    # Change to the correct directory
    script_dir = os.path.dirname(os.path.abspath(__file__))
    os.chdir(script_dir)
    
    # Run the test runner
    try:
        if len(sys.argv) > 1:
            # Pass arguments to test runner
            cmd = [sys.executable, "tests/test_runner.py"] + sys.argv[1:]
        else:
            # Run all tests by default
            cmd = [sys.executable, "tests/test_runner.py", "all"]
        
        result = subprocess.run(cmd, check=False)
        return result.returncode
        
    except FileNotFoundError:
        print("❌ Test runner not found. Make sure you're in the authentication_api directory.")
        return 1
    except Exception as e:
        print(f"❌ Error running tests: {e}")
        return 1

if __name__ == "__main__":
    exit_code = main()
    sys.exit(exit_code)