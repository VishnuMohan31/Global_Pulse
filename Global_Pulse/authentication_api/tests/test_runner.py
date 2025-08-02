#!/usr/bin/env python3
"""
Test runner for authentication API
Runs all tests and generates coverage reports
"""

import pytest
import sys
import os
from pathlib import Path

# Add the parent directory to the path
sys.path.insert(0, str(Path(__file__).parent.parent))

def run_tests():
    """Run all tests with coverage reporting"""
    
    # Test configuration
    pytest_args = [
        # Test discovery
        'tests/',
        
        # Verbose output
        '-v',
        
        # Show local variables in tracebacks
        '-l',
        
        # Coverage reporting
        '--cov=core',
        '--cov=security',
        '--cov-report=html:tests/coverage_html',
        '--cov-report=term-missing',
        '--cov-report=xml:tests/coverage.xml',
        
        # Test result reporting
        '--tb=short',
        
        # Warnings
        '-W', 'ignore::DeprecationWarning',
        
        # Parallel execution (if pytest-xdist is installed)
        # '-n', 'auto',
    ]
    
    print("🧪 Running Authentication API Tests")
    print("=" * 50)
    
    # Run tests
    exit_code = pytest.main(pytest_args)
    
    # Print summary
    print("\n" + "=" * 50)
    if exit_code == 0:
        print("✅ All tests passed!")
        print("📊 Coverage report generated in tests/coverage_html/")
    else:
        print("❌ Some tests failed!")
        print(f"Exit code: {exit_code}")
    
    return exit_code

def run_specific_module(module_name):
    """Run tests for a specific module"""
    
    module_map = {
        'utils': 'tests/test_utils.py',
        'models': 'tests/test_models.py',
        'config': 'tests/test_config.py',
        'routes': 'tests/test_routes.py',
        'security': 'tests/test_security.py',
        'app': 'tests/test_app.py'
    }
    
    if module_name not in module_map:
        print(f"❌ Unknown module: {module_name}")
        print(f"Available modules: {', '.join(module_map.keys())}")
        return 1
    
    test_file = module_map[module_name]
    
    pytest_args = [
        test_file,
        '-v',
        '-l',
        '--tb=short'
    ]
    
    print(f"🧪 Running tests for {module_name} module")
    print("=" * 50)
    
    return pytest.main(pytest_args)

def run_integration_tests():
    """Run integration tests only"""
    
    pytest_args = [
        'tests/test_routes.py',
        'tests/test_app.py',
        '-v',
        '-l',
        '--tb=short',
        '-k', 'not unit'  # Exclude unit tests if marked
    ]
    
    print("🧪 Running Integration Tests")
    print("=" * 50)
    
    return pytest.main(pytest_args)

def run_security_tests():
    """Run security tests only"""
    
    pytest_args = [
        'tests/test_security.py',
        'tests/test_utils.py::TestTokenRequiredDecorator',
        'tests/test_utils.py::TestSecurityIntegration',
        '-v',
        '-l',
        '--tb=short'
    ]
    
    print("🧪 Running Security Tests")
    print("=" * 50)
    
    return pytest.main(pytest_args)

def main():
    """Main test runner function"""
    
    if len(sys.argv) > 1:
        command = sys.argv[1]
        
        if command == 'all':
            return run_tests()
        elif command == 'integration':
            return run_integration_tests()
        elif command == 'security':
            return run_security_tests()
        elif command in ['utils', 'models', 'config', 'routes', 'security', 'app']:
            return run_specific_module(command)
        else:
            print(f"❌ Unknown command: {command}")
            print_usage()
            return 1
    else:
        return run_tests()

def print_usage():
    """Print usage information"""
    print("\n📖 Usage:")
    print("  python test_runner.py [command]")
    print("\n🔧 Commands:")
    print("  all         - Run all tests (default)")
    print("  integration - Run integration tests only")
    print("  security    - Run security tests only")
    print("  utils       - Run utils module tests")
    print("  models      - Run models module tests")
    print("  config      - Run config module tests")
    print("  routes      - Run routes module tests")
    print("  security    - Run security module tests")
    print("  app         - Run app module tests")
    print("\n📊 Coverage reports will be generated in tests/coverage_html/")

if __name__ == "__main__":
    exit_code = main()
    sys.exit(exit_code)