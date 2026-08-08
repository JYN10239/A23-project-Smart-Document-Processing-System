# A23 智能文档处理系统 (Smart Document Processing System)

![License](https://img.shields.io/badge/license-MIT-blue.svg)
![Version](https://img.shields.io/badge/version-1.0.0-green.svg)
![Docker](https://img.shields.io/badge/docker-supported-blue.svg)

> **2026 服务外包创新创业大赛参赛项目**
>
> 本项目构建了一个基于**云原生架构**的分布式、多源异构文档智能处理平台，实现了从原始非结构化数据提取，到业务模板精准填充的全自动化流水线。

## 🌟 核心亮点 (Key Features)

* **📦 分布式微服务架构 (Cloud-Native Microservices)**
  采用 Docker Compose 实现前端交互、逻辑编排、算法引擎的“三位一体”自动化部署，保证了环境的高度一致性与服务的高可用性。
* **🧠 低代码逻辑编排 (Low-Code Orchestration)**
  深度集成 **n8n** 作为中台大脑，支持复杂业务逻辑的可视化调度、灵活扩展与实时运行监控。
* **📄 异构文档深度兼容 (Heterogeneous Data Parsing)**
  自研基于 **FastAPI** 的高性能后端解析引擎，深度支持 `.docx`, `.xlsx`, `.md`, `.txt` 等多种非结构化及半结构化数据的精准解析。
* **🤖 AI 驱动的智能提取 (AI-Driven Extraction)**
  无缝对接大语言模型（如通义千问 Qwen），实现基于自然语言指令的智能意图识别、复杂数据清洗与字段的精确映射。

## 🏗️ 系统架构图 (Architecture)

本系统由三大核心组件协同构成，通过 Docker 内部桥接网络 (Bridge Network) 实现微服务间的高效通信：

* 🖥️ **Frontend (Streamlit)**：用户级操作界面。负责文件上传、自然语言需求输入及处理结果的实时预览。
* ⚙️ **Orchestrator (n8n)**：流程调度中枢。负责 Webhook 监听、AI 意图识别流转及跨服务任务分发。
* 🛠️ **Backend Engine (FastAPI)**：核心算子层。专注于执行高强度的文档解析、表头提取与模板自动化填充算法。

## 🚀 快速启动 (One-Click Deployment)

为了确保评阅专家测试环境的绝对一致性，系统强烈建议采用 **Docker 容器化**方案进行一键自动化部署。

### 1. 前置要求
* 宿主机已安装 Docker 及 Docker Compose。
* 已获取大语言模型（如通义千问）的 API Key。

### 2. 部署命令
在项目根目录下打开终端，执行以下命令：
```bash
docker-compose up -d --build
```
*系统将自动拉取基础镜像、完成环境依赖安装、并打通微服务内部网络链路。*

### 3. 服务访问入口
| 组件 | 访问路径 | 核心用途 |
| :--- | :--- | :--- |
| 🎨 **前端界面 (Frontend)** | `http://localhost:8501` | **主演示入口**，进行文档处理交互操作 |
| 🧠 **编排中台 (n8n)** | `http://localhost:8081` | 查看底层工作流运行轨迹、节点状态与日志 |
| 🔌 **后端 API (FastAPI)** | `http://localhost:8000/docs` | 查看算法引擎健康状态与 Swagger 接口文档 |

## ⚙️ 中台初始化配置 (Critical Configuration)

部署完成后，请进行以下简单配置以激活系统“大脑”：

1. **进入 n8n 控制台**：访问 `http://localhost:8081` 并根据提示创建初始本地管理员账号。
2. **导入工作流配置**：
   * 点击左侧菜单 `Workflows` -> 选择右上角 `Import from File`。
   * 依次选取项目根目录 `n8n_workflows/` 文件夹中的 `.json` 配置文件并导入。
3. **配置 AI 凭证**：
   * 在导入的工作流画布中，找到并双击大模型节点。
   * 在 `Credentials` 设置中填入提供的 API Key。
4. **激活服务**：点击右上角的 `Save` 保存配置，并拨动工作流右上角的开关至 **Active** 状态。

## 📂 项目结构规范 (Directory Structure)

```text
A23-Smart-Document-Processing/
├── n8n_workflows/           # n8n 工作流配置目录 (存放导出的 .json 文件)
├── api_server.py            # FastAPI 后端核心引擎算法
├── new_app.py               # Streamlit 前端交互逻辑
├── requirements.txt         # Python 运行环境依赖清单
├── Dockerfile.backend       # 后端引擎容器构建描述
├── Dockerfile.frontend      # 前端交互容器构建描述
├── docker-compose.yml       # 微服务全链路自动化编排文件
└── README.md                # 项目标准化说明文档 (本文件)
```
