# A23 Smart Document Processing System / 智能文档处理系统

![License](https://img.shields.io/badge/license-MIT-blue.svg)
![Version](https://img.shields.io/badge/version-1.0.0-green.svg)
![Docker](https://img.shields.io/badge/docker-supported-blue.svg)

🌐 **Language / 语言**: [English](#english-version) | [简体中文](#中文版)

---

<h2 id="english-version">🇬🇧 English Version</h2>

> **2026 Service Outsourcing Innovation and Entrepreneurship Competition Project**
>
> This project builds a distributed, multi-source heterogeneous document intelligent processing platform based on a **cloud-native architecture**, realizing a fully automated pipeline from raw unstructured data extraction to accurate business template filling.

### 🌟 Key Features

* **📦 Cloud-Native Microservices Architecture**
  Utilizes Docker Compose to achieve a "three-in-one" automated deployment of frontend interaction, logic orchestration, and algorithm engine, ensuring high environment consistency and service availability.
* **🧠 Low-Code Orchestration**
  Deeply integrates **n8n** as the central orchestration brain, supporting visual scheduling, flexible scaling, and real-time monitoring of complex business logic.
* **📄 Heterogeneous Data Parsing**
  A self-developed high-performance backend parsing engine based on **FastAPI**, deeply supporting accurate parsing of various unstructured and semi-structured data such as `.docx`, `.xlsx`, `.md`, and `.txt`.
* **🤖 AI-Driven Extraction**
  Seamlessly connects with Large Language Models (e.g., Qwen) to achieve intelligent intent recognition, complex data cleaning, and precise field mapping based on natural language instructions.

### 🏗️ System Architecture

This system consists of three core components, achieving efficient inter-service communication via the Docker Bridge Network:

* 🖥️ **Frontend (Streamlit)**: User interface. Responsible for file uploads, natural language requirement input, and real-time result preview.
* ⚙️ **Orchestrator (n8n)**: Process scheduling center. Responsible for Webhook listening, AI intent routing, and cross-service task distribution.
* 🛠️ **Backend Engine (FastAPI)**: Core calculation layer. Focuses on executing high-intensity document parsing, table header extraction, and automated template filling algorithms.

### 🚀 Quick Start (One-Click Deployment)

To ensure absolute consistency in the evaluation environment, we strongly recommend using the **Docker containerization** solution for one-click deployment.

#### 1. Prerequisites
* Docker and Docker Compose installed on the host machine.
* An API Key for a Large Language Model (e.g., Qwen).
  * *(For evaluation purposes, we provide a test key: `sk-e77fd6804a594292be1d15631cf41c58`)*

#### 2. Deployment Command
Open a terminal in the project root directory and execute:
```bash
docker-compose up -d --build
```
*The system will automatically pull base images, install dependencies, and configure internal network links.*

#### 3. Service Access Ports
| Component | Access URL | Core Purpose |
| :--- | :--- | :--- |
| 🎨 **Frontend** | `http://localhost:8501` | **Main demo entry**, document processing interaction |
| 🧠 **Orchestrator (n8n)** | `http://localhost:8081` | View workflow execution, node status, and logs |
| 🔌 **Backend API** | `http://localhost:8000/docs` | View engine health status and Swagger API docs |

### ⚙️ Critical Configuration

After deployment, please perform the following simple configuration to activate the system's "brain":

1. **Access n8n Console**: Visit `http://localhost:8081` and create an initial local admin account.
2. **Import Workflow**:
   * Click `Workflows` on the left menu -> select `Import from File` in the top right.
   * Select and import the `.json` configuration files sequentially from the `n8n_workflows/` directory.
3. **Configure AI Credentials**:
   * Double-click the LLM node in the imported workflow canvas.
   * Enter the provided API Key in the `Credentials` settings.
4. **Activate Service**: Click `Save` in the top right and toggle the workflow switch to **Active**.

### 📂 Directory Structure

```text
A23-Smart-Document-Processing/
├── n8n_workflows/           # n8n workflow configs (exported .json files)
├── api_server.py            # FastAPI backend core engine
├── new_app.py               # Streamlit frontend logic
├── requirements.txt         # Python dependencies
├── Dockerfile.backend       # Backend container build instructions
├── Dockerfile.frontend      # Frontend container build instructions
├── docker-compose.yml       # Microservices orchestration file
└── README.md                # Standardized documentation (this file)
```

---

<h2 id="中文版">🇨🇳 中文版</h2>

> **2026 服务外包创新创业大赛参赛项目**
>
> 本项目构建了一个基于**云原生架构**的分布式、多源异构文档智能处理平台，实现了从原始非结构化数据提取，到业务模板精准填充的全自动化流水线。

### 🌟 核心亮点

* **📦 分布式微服务架构 (Cloud-Native Microservices)**
  采用 Docker Compose 实现前端交互、逻辑编排、算法引擎的“三位一体”自动化部署，保证了环境的高度一致性与服务的高可用性。
* **🧠 低代码逻辑编排 (Low-Code Orchestration)**
  深度集成 **n8n** 作为中台大脑，支持复杂业务逻辑的可视化调度、灵活扩展与实时运行监控。
* **📄 异构文档深度兼容 (Heterogeneous Data Parsing)**
  自研基于 **FastAPI** 的高性能后端解析引擎，深度支持 `.docx`, `.xlsx`, `.md`, `.txt` 等多种非结构化及半结构化数据的精准解析。
* **🤖 AI 驱动的智能提取 (AI-Driven Extraction)**
  无缝对接大语言模型（如通义千问 Qwen），实现基于自然语言指令的智能意图识别、复杂数据清洗与字段的精确映射。

### 🏗️ 系统架构图

本系统由三大核心组件协同构成，通过 Docker 内部桥接网络 (Bridge Network) 实现微服务间的高效通信：

* 🖥️ **Frontend (Streamlit)**：用户级操作界面。负责文件上传、自然语言需求输入及处理结果的实时预览。
* ⚙️ **Orchestrator (n8n)**：流程调度中枢。负责 Webhook 监听、AI 意图识别流转及跨服务任务分发。
* 🛠️ **Backend Engine (FastAPI)**：核心算子层。专注于执行高强度的文档解析、表头提取与模板自动化填充算法。

### 🚀 快速启动

为了确保评阅专家测试环境的绝对一致性，系统强烈建议采用 **Docker 容器化**方案进行一键自动化部署。

#### 1. 前置要求
* 宿主机已安装 Docker 及 Docker Compose。
* 已获取大语言模型（如通义千问）的 API Key。
  * *(为方便评阅，我们在此提供测试专用 Key：`sk-e77fd6804a594292be1d15631cf41c58`)*

#### 2. 部署命令
在项目根目录下打开终端，执行以下命令：
```bash
docker-compose up -d --build
```
*系统将自动拉取基础镜像、完成环境依赖安装、并打通微服务内部网络链路。*

#### 3. 服务访问入口
| 组件 | 访问路径 | 核心用途 |
| :--- | :--- | :--- |
| 🎨 **前端界面 (Frontend)** | `http://localhost:8501` | **主演示入口**，进行文档处理交互操作 |
| 🧠 **编排中台 (n8n)** | `http://localhost:8081` | 查看底层工作流运行轨迹、节点状态与日志 |
| 🔌 **后端 API (FastAPI)** | `http://localhost:8000/docs` | 查看算法引擎健康状态与 Swagger 接口文档 |

### ⚙️ 中台初始化配置

部署完成后，请进行以下简单配置以激活系统“大脑”：

1. **进入 n8n 控制台**：访问 `http://localhost:8081` 并根据提示创建初始本地管理员账号。
2. **导入工作流配置**：
   * 点击左侧菜单 `Workflows` -> 选择右上角 `Import from File`。
   * 依次选取项目根目录 `n8n_workflows/` 文件夹中的 `.json` 配置文件并导入。
3. **配置 AI 凭证**：
   * 在导入的工作流画布中，找到并双击大模型节点。
   * 在 `Credentials` 设置中填入提供的 API Key。
4. **激活服务**：点击右上角的 `Save` 保存配置，并拨动工作流右上角的开关至 **Active** 状态。

### 📂 项目结构规范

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
