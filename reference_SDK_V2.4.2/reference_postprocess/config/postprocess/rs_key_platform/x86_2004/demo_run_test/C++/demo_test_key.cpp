/******************************************************************************
 * Copyright 2024 RoboSense All rights reserved.
 * Suteng Innovation Technology Co., Ltd. www.robosense.ai

 *****************************************************************************/
#include <signal.h>
#include <unistd.h>
#include <iostream>
#include <vector>
#include <thread>
#include "key_request_impl.h"

bool start_ = true;
/**
 * @brief  signal handler
 * @note   will be called if receive ctrl+c signal from keyboard during the progress
 *         (all the threads in progress will be stopped and the progress end)
 * @param  sig: the input signal
 * @retval None
 */

static void s_signal_handler(int sig)
{
    start_ = false;
    switch (sig)
    {
        case SIGTERM:
        case SIGHUP:
        case SIGQUIT:
        case SIGINT:
            exit(1);
            break;
        default:
            break;
    }
}

void threadFunction()
{
    std::vector<std::string> modules_name = { "RS_colorMAp" };
    http_key_check_impl check_impl;
    bool vaildStatus = check_impl.requestSDKKey(modules_name);
    std::this_thread::sleep_for(std::chrono::milliseconds(10000));
    check_impl.releaseSDKKey();
}

int main(int argc, char **argv)
{
    signal(SIGHUP, s_signal_handler);
    signal(SIGTERM, s_signal_handler);
    signal(SIGINT, s_signal_handler);
    signal(SIGQUIT, s_signal_handler);
    signal(SIGCHLD, SIG_IGN);

    std::vector<std::thread> threadsVec;
    int numThreads = 1;
    for (int i = 0; i < numThreads; ++i)
    {
        threadsVec.emplace_back(threadFunction);
    }

    for (auto& t : threadsVec)
    {
        if (t.joinable())
        {
            t.join();
        }
    }

    return 0;
}