/******************************************************************************
 * Copyright 2017 RoboSense All rights reserved.
 * Suteng Innovation Technology Co., Ltd. www.robosense.ai

 * This software is provided to you directly by RoboSense and might
 * only be used to access RoboSense LiDAR. Any compilation,
 * modification, exploration, reproduction and redistribution are
 * restricted without RoboSense's prior consent.

 * THIS SOFTWARE IS PROVIDED "AS IS" AND ANY EXPRESSED OR IMPLIED
 * WARRANTIES, INCLUDING, BUT NOT LIMITED TO, THE IMPLIED WARRANTIES
 * OF MERCHANTABILITY AND FITNESS FOR A PARTICULAR PURPOSE ARE
 * DISCLAIMED. IN NO EVENT SHALL ROBOSENSE BE LIABLE FOR ANY DIRECT,
 * INDIRECT, INCIDENTAL, SPECIAL, EXEMPLARY, OR CONSEQUENTIAL DAMAGES
 * (INCLUDING, BUT NOT LIMITED TO, PROCUREMENT OF SUBSTITUTE GOODS OR
 * SERVICES; LOSS OF USE, DATA, OR PROFITS; OR BUSINESS INTERRUPTION)
 * HOWEVER CAUSED AND ON ANY THEORY OF LIABILITY, WHETHER IN CONTRACT,
 * STRICT LIABILITY, OR TORT (INCLUDING NEGLIGENCE OR OTHERWISE) ARISING
 * IN ANY WAY OUT OF THE USE OF THIS SOFTWARE, EVEN IF ADVISED OF THE
 * POSSIBILITY OF SUCH DAMAGE.
 *****************************************************************************/

#ifndef RS_ROSPARAM_H_
#define RS_ROSPARAM_H_

#include <ros/ros.h>
#include <thread>
#include "utils/ros_utils.h"
#include "utils/utils.h"
#define RS_STATE_PARAM_NAME "/rs_reference_preprocess_state"
#define RS_LIST_PARAM_NAME "/rs_reference_preprocess_list"
#define RS_STATE_LIST_PARAM_NAME "/rs_reference_preprocess_state_list"
#define RS_CHECK_TIMEOUT 15 // s

using namespace robosense::reference;
namespace robosense
{

    class RSRosParam
    {
    public:
        RSRosParam();
        ~RSRosParam();
        void setRunFlag(bool _flag)
        {
            m_runFlag = _flag;
            m_updateStateFlag = _flag;
        };
        void regParamCallBack(std::function<void()> &_callBack) { m_callBack = _callBack; };
        void init();
        void done();

    private:
        bool updateStateString(std::string &str);
        bool checkTimeout();
        void updateParam();
        void start();
        void addParam();
        void updateStateStringThread();
        void updateTimeoutParam();

        bool checkState();
        std::vector<std::string> m_nodeNameList;
        std::vector<std::string> m_stateNameList;

        bool m_runFlag = false;
        std::thread m_thread;
        std::function<void()> m_callBack;
        std::string m_state_param;
        double m_time = 0;

        bool m_updateStateFlag = false;
        std::thread m_updateStateThread;
    };

} // namespace robosense
#endif