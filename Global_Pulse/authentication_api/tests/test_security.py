"""
Unit tests for security modules
"""

import pytest
from datetime import datetime, timedelta
from unittest.mock import patch, MagicMock

# Test security modules if available
try:
    from security.token_blacklist import TokenBlacklist, blacklist
    from security.security_monitor import SecurityMonitor, security_monitor
    SECURITY_AVAILABLE = True
except ImportError:
    SECURITY_AVAILABLE = False

@pytest.mark.skipif(not SECURITY_AVAILABLE, reason="Security modules not available")
class TestTokenBlacklist:
    """Test TokenBlacklist functionality"""
    
    def test_token_blacklist_creation(self):
        """Test TokenBlacklist instance creation"""
        tb = TokenBlacklist()
        assert tb is not None
        assert tb.redis_client is None
        assert isinstance(tb.memory_blacklist, set)
    
    def test_token_blacklist_with_redis(self):
        """Test TokenBlacklist with Redis client"""
        mock_redis = MagicMock()
        tb = TokenBlacklist(redis_client=mock_redis)
        
        assert tb.redis_client == mock_redis
    
    def test_get_token_hash(self):
        """Test token hash generation"""
        tb = TokenBlacklist()
        token = "test.jwt.token"
        
        hash1 = tb._get_token_hash(token)
        hash2 = tb._get_token_hash(token)
        
        assert hash1 == hash2  # Same token should produce same hash
        assert len(hash1) == 64  # SHA256 produces 64 character hex string
        assert hash1 != token  # Hash should be different from original
    
    def test_blacklist_token_memory(self):
        """Test token blacklisting with memory storage"""
        tb = TokenBlacklist()
        token = "test.jwt.token"
        
        # Initially not blacklisted
        assert not tb.is_blacklisted(token)
        
        # Blacklist the token
        tb.blacklist_token(token, reason="test")
        
        # Should now be blacklisted
        assert tb.is_blacklisted(token)
    
    def test_blacklist_token_redis(self):
        """Test token blacklisting with Redis storage"""
        mock_redis = MagicMock()
        tb = TokenBlacklist(redis_client=mock_redis)
        token = "test.jwt.token"
        
        # Blacklist the token
        tb.blacklist_token(token, reason="test")
        
        # Verify Redis setex was called
        mock_redis.setex.assert_called_once()
        
        # Test is_blacklisted with Redis
        mock_redis.exists.return_value = True
        assert tb.is_blacklisted(token)
        
        mock_redis.exists.return_value = False
        assert not tb.is_blacklisted(token)
    
    def test_blacklist_different_tokens(self):
        """Test blacklisting different tokens"""
        tb = TokenBlacklist()
        token1 = "test.jwt.token1"
        token2 = "test.jwt.token2"
        
        # Blacklist only token1
        tb.blacklist_token(token1, reason="test")
        
        assert tb.is_blacklisted(token1)
        assert not tb.is_blacklisted(token2)
    
    def test_blacklist_reasons(self):
        """Test blacklisting with different reasons"""
        tb = TokenBlacklist()
        token = "test.jwt.token"
        
        # Test different reasons don't affect functionality
        tb.blacklist_token(token, reason="user_logout")
        assert tb.is_blacklisted(token)
        
        # Clear and test another reason
        tb.memory_blacklist.clear()
        tb.blacklist_token(token, reason="suspicious_activity")
        assert tb.is_blacklisted(token)
    
    def test_global_blacklist_instance(self):
        """Test global blacklist instance"""
        assert blacklist is not None
        assert isinstance(blacklist, TokenBlacklist)

@pytest.mark.skipif(not SECURITY_AVAILABLE, reason="Security modules not available")
class TestSecurityMonitor:
    """Test SecurityMonitor functionality"""
    
    def test_security_monitor_creation(self):
        """Test SecurityMonitor instance creation"""
        sm = SecurityMonitor()
        assert sm is not None
        assert hasattr(sm, 'token_usage')
        assert hasattr(sm, 'user_sessions')
    
    def test_record_token_usage(self):
        """Test recording token usage"""
        sm = SecurityMonitor()
        token = "test.jwt.token"
        user_id = 123
        ip_address = "192.168.1.100"
        user_agent = "Mozilla/5.0 Test Browser"
        
        # Record usage
        sm.record_token_usage(token, user_id, ip_address, user_agent)
        
        # Verify recording
        token_hash = sm._get_token_hash(token)
        assert token_hash in sm.token_usage
        assert len(sm.token_usage[token_hash]) == 1
        
        usage_record = sm.token_usage[token_hash][0]
        assert usage_record['user_id'] == user_id
        assert usage_record['ip_address'] == ip_address
        assert usage_record['user_agent'] == user_agent
        assert 'timestamp' in usage_record
    
    def test_record_multiple_usages(self):
        """Test recording multiple token usages"""
        sm = SecurityMonitor()
        token = "test.jwt.token"
        user_id = 123
        
        # Record multiple usages
        sm.record_token_usage(token, user_id, "192.168.1.100", "Browser1")
        sm.record_token_usage(token, user_id, "192.168.1.101", "Browser2")
        
        token_hash = sm._get_token_hash(token)
        assert len(sm.token_usage[token_hash]) == 2
    
    def test_detect_suspicious_activity_insufficient_data(self):
        """Test suspicious activity detection with insufficient data"""
        sm = SecurityMonitor()
        token = "test.jwt.token"
        user_id = 123
        
        # No previous usage
        is_suspicious, reasons = sm.detect_suspicious_activity(
            token, user_id, "192.168.1.100", "Browser"
        )
        
        assert not is_suspicious
        assert "Insufficient data" in reasons
    
    def test_detect_suspicious_activity_ip_change(self):
        """Test suspicious activity detection for rapid IP changes"""
        sm = SecurityMonitor()
        token = "test.jwt.token"
        user_id = 123
        
        # Record initial usage
        sm.record_token_usage(token, user_id, "192.168.1.100", "Browser")
        
        # Simulate rapid IP change (within 5 minutes)
        with patch('security.security_monitor.datetime') as mock_datetime:
            # Mock current time to be just 2 minutes later
            initial_time = datetime.utcnow()
            mock_datetime.utcnow.return_value = initial_time + timedelta(minutes=2)
            
            is_suspicious, reasons = sm.detect_suspicious_activity(
                token, user_id, "10.0.0.1", "Browser"  # Different IP
            )
            
            assert is_suspicious
            assert any("IP address changed rapidly" in reason for reason in reasons)
    
    def test_detect_suspicious_activity_user_agent_change(self):
        """Test suspicious activity detection for user agent changes"""
        sm = SecurityMonitor()
        token = "test.jwt.token"
        user_id = 123
        
        # Record initial usage
        sm.record_token_usage(token, user_id, "192.168.1.100", "Browser1")
        
        # Different user agent
        is_suspicious, reasons = sm.detect_suspicious_activity(
            token, user_id, "192.168.1.100", "Browser2"  # Different user agent
        )
        
        assert is_suspicious
        assert any("Different device/browser detected" in reason for reason in reasons)
    
    def test_detect_suspicious_activity_multiple_ips(self):
        """Test suspicious activity detection for too many IPs"""
        sm = SecurityMonitor()
        token = "test.jwt.token"
        user_id = 123
        
        # Record usage from multiple IPs
        ips = ["192.168.1.100", "10.0.0.1", "172.16.0.1", "203.0.113.1"]
        for ip in ips:
            sm.record_token_usage(token, user_id, ip, "Browser")
        
        # Check for suspicious activity
        is_suspicious, reasons = sm.detect_suspicious_activity(
            token, user_id, "198.51.100.1", "Browser"  # 5th different IP
        )
        
        assert is_suspicious
        assert any("Token used from too many locations" in reason for reason in reasons)
    
    def test_get_user_active_sessions(self):
        """Test getting user active sessions"""
        sm = SecurityMonitor()
        user_id = 123
        
        # Record some sessions
        sm.record_token_usage("token1", user_id, "192.168.1.100", "Browser1")
        sm.record_token_usage("token2", user_id, "192.168.1.101", "Browser2")
        sm.record_token_usage("token3", user_id, "192.168.1.100", "Browser1")  # Same IP/UA
        
        sessions = sm.get_user_active_sessions(user_id)
        
        assert isinstance(sessions, list)
        assert len(sessions) >= 1  # Should group by IP/UA
        
        for session in sessions:
            assert 'ip_address' in session
            assert 'user_agent' in session
            assert 'first_seen' in session
            assert 'last_seen' in session
            assert 'request_count' in session
    
    def test_get_user_active_sessions_empty(self):
        """Test getting active sessions for user with no activity"""
        sm = SecurityMonitor()
        user_id = 999  # Non-existent user
        
        sessions = sm.get_user_active_sessions(user_id)
        
        assert isinstance(sessions, list)
        assert len(sessions) == 0
    
    def test_token_usage_cleanup(self):
        """Test that old token usage records are cleaned up"""
        sm = SecurityMonitor()
        token = "test.jwt.token"
        user_id = 123
        
        # Mock old timestamp
        with patch('security.security_monitor.datetime') as mock_datetime:
            old_time = datetime.utcnow() - timedelta(hours=25)  # Older than 24 hours
            mock_datetime.utcnow.return_value = old_time
            
            # Record old usage
            sm.record_token_usage(token, user_id, "192.168.1.100", "Browser")
            
            # Reset to current time
            mock_datetime.utcnow.return_value = datetime.utcnow()
            
            # Record new usage (should trigger cleanup)
            sm.record_token_usage(token, user_id, "192.168.1.100", "Browser")
            
            # Old record should be cleaned up
            token_hash = sm._get_token_hash(token)
            assert len(sm.token_usage[token_hash]) == 1
    
    def test_global_security_monitor_instance(self):
        """Test global security monitor instance"""
        assert security_monitor is not None
        assert isinstance(security_monitor, SecurityMonitor)

@pytest.mark.skipif(not SECURITY_AVAILABLE, reason="Security modules not available")
class TestSecurityIntegration:
    """Test integration between security modules"""
    
    def test_blacklist_and_monitor_integration(self):
        """Test integration between blacklist and monitor"""
        tb = TokenBlacklist()
        sm = SecurityMonitor()
        
        token = "test.jwt.token"
        user_id = 123
        
        # Record usage in monitor
        sm.record_token_usage(token, user_id, "192.168.1.100", "Browser")
        
        # Blacklist token
        tb.blacklist_token(token, reason="integration_test")
        
        # Verify both systems work independently
        assert tb.is_blacklisted(token)
        
        token_hash = sm._get_token_hash(token)
        assert token_hash in sm.token_usage
    
    def test_suspicious_activity_auto_blacklist_scenario(self):
        """Test scenario where suspicious activity leads to auto-blacklisting"""
        tb = TokenBlacklist()
        sm = SecurityMonitor()
        
        token = "test.jwt.token"
        user_id = 123
        
        # Record usage from multiple IPs to trigger suspicious activity
        ips = ["192.168.1.100", "10.0.0.1", "172.16.0.1", "203.0.113.1"]
        for ip in ips:
            sm.record_token_usage(token, user_id, ip, "Browser")
        
        # Check for suspicious activity
        is_suspicious, reasons = sm.detect_suspicious_activity(
            token, user_id, "198.51.100.1", "Browser"
        )
        
        # If suspicious, blacklist the token
        if is_suspicious and "Token used from too many locations" in reasons:
            tb.blacklist_token(token, reason="suspicious_activity")
        
        assert is_suspicious
        assert tb.is_blacklisted(token)

class TestSecurityModuleAvailability:
    """Test behavior when security modules are not available"""
    
    def test_import_fallback(self):
        """Test that the system works even without security modules"""
        # This test always runs regardless of security module availability
        
        # Test that we can import core modules without security
        from core.utils import token_required, BLACKLISTED_TOKENS
        from core.routes import auth_bp
        
        assert token_required is not None
        assert BLACKLISTED_TOKENS is not None
        assert auth_bp is not None
    
    @patch('core.utils.security_monitor', side_effect=ImportError)
    def test_token_required_without_security_monitor(self, mock_import, app_context, valid_token):
        """Test token_required decorator works without security monitor"""
        from core.utils import token_required
        
        @token_required
        def test_route():
            return {"message": "success"}
        
        with patch('core.utils.get_token_from_header', return_value=valid_token):
            with patch('core.utils.request') as mock_request:
                mock_request.remote_addr = '127.0.0.1'
                mock_request.headers.get.return_value = 'Test User Agent'
                
                result = test_route()
                assert result == {"message": "success"}
    
    @patch('core.utils.blacklist', side_effect=ImportError)
    def test_token_required_without_enhanced_blacklist(self, mock_import, app_context, valid_token):
        """Test token_required decorator falls back to simple blacklist"""
        from core.utils import token_required, BLACKLISTED_TOKENS
        
        @token_required
        def test_route():
            return {"message": "success"}
        
        # Add token to simple blacklist
        BLACKLISTED_TOKENS.add(valid_token)
        
        with patch('core.utils.get_token_from_header', return_value=valid_token):
            result, status_code = test_route()
            assert status_code == 401
            assert 'revoked' in result.json['error']

class TestSecurityEdgeCases:
    """Test edge cases in security modules"""
    
    @pytest.mark.skipif(not SECURITY_AVAILABLE, reason="Security modules not available")
    def test_empty_token_handling(self):
        """Test handling of empty or None tokens"""
        tb = TokenBlacklist()
        
        # Test with empty string
        empty_token = ""
        tb.blacklist_token(empty_token, reason="test")
        assert tb.is_blacklisted(empty_token)
        
        # Test with None (should not crash)
        try:
            tb.blacklist_token(None, reason="test")
            tb.is_blacklisted(None)
        except (TypeError, AttributeError):
            # Expected behavior for None input
            pass
    
    @pytest.mark.skipif(not SECURITY_AVAILABLE, reason="Security modules not available")
    def test_special_characters_in_tokens(self):
        """Test handling of tokens with special characters"""
        tb = TokenBlacklist()
        sm = SecurityMonitor()
        
        special_token = "test.jwt.token!@#$%^&*()_+-=[]{}|;':\",./<>?"
        user_id = 123
        
        # Should handle special characters without issues
        tb.blacklist_token(special_token, reason="test")
        assert tb.is_blacklisted(special_token)
        
        sm.record_token_usage(special_token, user_id, "127.0.0.1", "Browser")
        token_hash = sm._get_token_hash(special_token)
        assert token_hash in sm.token_usage
    
    @pytest.mark.skipif(not SECURITY_AVAILABLE, reason="Security modules not available")
    def test_concurrent_access_simulation(self):
        """Test simulation of concurrent access to security modules"""
        tb = TokenBlacklist()
        sm = SecurityMonitor()
        
        token = "test.jwt.token"
        user_id = 123
        
        # Simulate multiple concurrent operations
        for i in range(10):
            sm.record_token_usage(token, user_id, f"192.168.1.{i}", f"Browser{i}")
            
            if i == 5:
                tb.blacklist_token(token, reason="concurrent_test")
        
        # Verify final state
        assert tb.is_blacklisted(token)
        token_hash = sm._get_token_hash(token)
        assert len(sm.token_usage[token_hash]) == 10