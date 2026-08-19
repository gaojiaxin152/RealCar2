import os
import sys
from ctypes import CDLL, c_void_p, c_char_p, c_size_t, c_bool, POINTER, cast

_libpath = os.path.join("/home/sti/workspace/rs_key_verification/rs_key_platform/x86_2004/lib", "librs_key_platform.so")
_lib = CDLL(_libpath)

_lib.create_http_key_check.argtypes = []
_lib.create_http_key_check.restype  = c_void_p

_lib.destroy_http_key_check.argtypes = [c_void_p]
_lib.destroy_http_key_check.restype  = None

_lib.request_sdk_key.argtypes = [c_void_p,
                                 POINTER(c_char_p),
                                 c_size_t]
_lib.request_sdk_key.restype  = c_bool

_lib.release_sdk_key.argtypes = [c_void_p]
_lib.release_sdk_key.restype  = None


class HttpKeyCheck:
    def __init__(self):
        self._h = _lib.create_http_key_check()
        if not self._h:
            raise RuntimeError("failed to create HttpKeyCheck")

    def request_sdk_key(self, *module_names):
        """
        支持两种调用方式：
          1) request_sdk_key("modA", "modB", ...)
          2) request_sdk_key(["modA", "modB", ...])
        返回: bool
        """
        if len(module_names) == 1 and hasattr(module_names[0], "__iter__") \
           and not isinstance(module_names[0], (str, bytes)):
            modules = list(module_names[0])
        else:
            modules = list(module_names)

        count = len(modules)
        if count == 0:
            return False

        arr_type = c_char_p * count
        arr = arr_type(*(m.encode("utf-8") for m in modules))

        arr_ptr = cast(arr, POINTER(c_char_p))
        return _lib.request_sdk_key(self._h, arr_ptr, c_size_t(count))

    def release_sdk_key(self):
        _lib.release_sdk_key(self._h)

    def __del__(self):
        if getattr(self, "_h", None):
            _lib.destroy_http_key_check(self._h)
            self._h = None

checker = HttpKeyCheck()
ok = checker.request_sdk_key(["RS_colorMAp"])
print("RequestSDKKey:", ok)
checker.release_sdk_key()