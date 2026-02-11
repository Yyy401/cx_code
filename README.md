# Android 自动化测试平台 (Pro)

![Platform](https://img.shields.io/badge/Platform-Windows%20%7C%20Linux-blue)
![Python](https://img.shields.io/badge/Python-3.8%2B-green)
![Vue](https://img.shields.io/badge/Frontend-Vue3%20%2B%20ElementPlus-orange)

基于 Python (FastAPI) + uiautomator2 的分布式 Android 自动化测试平台。支持多设备并发执行、脚本热更新、实时日志监控及零配置 Agent 部署。

## 📂 目录结构

```text
├── agent/          # 设备端 Agent (负责执行测试指令)
├── server/         # 服务端控制台 (负责脚本管理、任务分发)
├── test_cases/     # 测试脚本仓库 (Python 脚本)
└── README.md       # 说明文档1
