#ifndef RS_SOCKET_H
#define RS_SOCKET_H
#include <iostream>
#include <cstdlib>
#include <string.h>
#include <stdlib.h>
#include <stdio.h>
#include <unistd.h>
#include <fcntl.h>
#include <errno.h>
#include <netdb.h>
#include <stdarg.h>
#include <netinet/in.h>
#include <arpa/inet.h>
#include <sys/types.h>
#include <sys/socket.h>
#include <functional>

class RsSocket
{
private:
    static void *recvCommand(void *);
    int sockfd_;
    std::function<void(std::string)> callBack_;
    std::string _name = "";
public:
    RsSocket();
    RsSocket(std::string ip, int port);
    ~RsSocket();
    // void regRevc(const std::function<void(int)> callBack);
    void regRevc(const std::function<void(std::string)> callBack);
    void init();
    void sendMsg(std::string msg);
    void setName(std::string name);

    int port_;
    std::string ip_;
    
};
#endif // RS_SOCKET_H


