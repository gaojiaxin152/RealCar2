#ifndef KEY_REQUEST_IMPL_H
#define KEY_REQUEST_IMPL_H

#include <iostream>
#include <string>
#include <vector>

class http_key_check;

class http_key_check_impl
{
public:
    http_key_check_impl();
    ~http_key_check_impl();
    bool requestSDKKey(const std::vector<std::string>& module_names);
    void releaseSDKKey();

private:
    http_key_check* http_key_check_;
};

#endif // KEY_REQUEST_IMPL_H







