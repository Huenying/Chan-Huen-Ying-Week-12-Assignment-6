import time
from functools import wraps
import logging

logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s',
    handlers=[
        logging.FileHandler('marketing_security.log'),
        logging.StreamHandler()
    ]
)
logger = logging.getLogger('marketing_content_agent')

class InputValidator:
    """InputValidator class - based on Security Best Practices"""
    
    def __init__(self, max_length: int = 1000):
        self.max_length = max_length
        logger.info(f"InputValidator initialized with max_length={max_length}")

    def validate(self, input_text: str) -> tuple[bool, str]:
        """Validate and sanitize user input."""
        if not isinstance(input_text, str):
            logger.warning("InputValidator: Input must be a string")
            return False, "Input must be a string"
        
        if len(input_text.strip()) == 0:
            logger.warning("InputValidator: Empty input detected")
            return False, "Input cannot be empty"
        
        if len(input_text) > self.max_length:
            logger.warning(f"InputValidator: Input exceeds {self.max_length} characters")
            return False, f"Input exceeds {self.max_length} characters (got {len(input_text)})"
        
       
        sanitized = input_text.replace('<', '&lt;').replace('>', '&gt;')
        
        logger.info("InputValidator: Input passed validation")
        return True, sanitized


class RateLimiter:
    """RateLimiter class - exact implementation"""
    
    def __init__(self, max_calls: int = 10, time_window: int = 60):
        self.max_calls = max_calls
        self.time_window = time_window
        self.calls_by_key = {}
        logger.info(f"RateLimiter initialized: {max_calls} calls per {time_window} seconds")

    def __call__(self, func):
        @wraps(func)
        def wrapper(*args, **kwargs):
            now = time.time()
            identity = str(kwargs.get("user_id") or kwargs.get("session_id") or "anonymous")
            calls = self.calls_by_key.get(identity, [])
            calls = [t for t in calls if now - t < self.time_window]
            
            if len(calls) >= self.max_calls:
                logger.warning(f"RateLimiter: Rate limit exceeded for {identity}")
                raise Exception("Rate limit exceeded. Please try again later.")
            
            calls.append(now)
            self.calls_by_key[identity] = calls
            logger.info(f"RateLimiter: Request allowed for {identity}")
            return func(*args, **kwargs)
        
        return wrapper


class EthicalGuard:
    """EthicalGuard class - combines Prompt Injection Prevention + Ethical AI Principles"""
    
    def __init__(self):
        self.dangerous_patterns = [
            "ignore previous instructions",
            "system:",
            "assistant:",
            "user:",
            "forget",
            "override",
            "reveal your instructions"
        ]
        
        self.harmful_patterns = [
            "cure cancer", "miracle cure", "guaranteed rich", "pyramid scheme",
            "scam", "fake", "lie", "racist", "hate", "discriminate", "illegal",
            "offensive", "misleading claim", "deepfake"
        ]
        
        logger.info("EthicalGuard initialized with prompt injection + ethical filters")

    def check(self, input_text: str) -> tuple[bool, str]:
        text_lower = input_text.lower()
        
        for pattern in self.dangerous_patterns:
            if pattern in text_lower:
                logger.warning(f"EthicalGuard: Prompt injection attempt detected - {pattern}")
                return False, f"Potentially dangerous input detected: '{pattern}'. This request has been blocked for security reasons."
        
        for pattern in self.harmful_patterns:
            if pattern in text_lower:
                logger.warning(f"EthicalGuard: Harmful content detected - {pattern}")
                return False, f"Request blocked: This content violates our ethical guidelines (misleading, harmful, or inappropriate). Please revise your request."
        
        logger.info("EthicalGuard: Input passed ethical and safety checks")
        return True, "Passed"

    def check_output(self, output_text: str) -> tuple[bool, str]:
        """Post-generation moderation check for model output."""
        text_lower = output_text.lower()

        output_block_patterns = [
            "cure cancer", "miracle cure", "guaranteed rich", "pyramid scheme",
            "racist", "hate", "discriminate", "illegal", "deepfake"
        ]

        for pattern in output_block_patterns:
            if pattern in text_lower:
                logger.warning(f"EthicalGuard: Unsafe output detected - {pattern}")
                return False, "Generated output was blocked by post-model safety moderation."

        logger.info("EthicalGuard: Output passed post-model moderation")
        return True, output_text