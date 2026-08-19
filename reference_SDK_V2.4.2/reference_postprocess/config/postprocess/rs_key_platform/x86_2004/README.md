# rs_key_verification

## Getting started

### C++ 接口调用

std::vector<std::string> modules_name = {"rs_label_tool", "rs_data_system", "rs_color_map"};
http_key_check_impl check_impl;
check_impl.requestSDKKey(modules_name);
.......
check_impl.releaseSDKKey();


### Python 接口调用

可参考提供的demo_run_test/python

注意修改成具体的路径：module_path = '/home/sti/Pictures/rs_key_platform/x86_2004/lib/rs_key_platform_python.cpython-38-x86_64-linux-gnu.so'
