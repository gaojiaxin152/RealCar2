
import importlib.util
import sys

# 动态库路径
module_path = '/home/sti/workspace/rs_key_verification/rs_key_platform/x86_2004/lib/rs_key_platform_python.cpython-38-x86_64-linux-gnu.so'

# 加载模块
spec = importlib.util.spec_from_file_location("rs_key_validator", module_path)
rs_key_validator = importlib.util.module_from_spec(spec)
sys.modules["rs_key_validator"] = rs_key_validator
spec.loader.exec_module(rs_key_validator)

# 使用模块
validator = rs_key_validator.HttpKeyValidator()
result = validator.request_sdk_key(["RS_colorMAp"])
print("SDK Key Request Result:", result)
validator.release_sdk_key()