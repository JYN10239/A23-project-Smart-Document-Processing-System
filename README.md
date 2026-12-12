# 智能文档处理系统 | Smart Document Processing

![License](https://img.shields.io/badge/license-MIT-blue.svg)
![Version](https://img.shields.io/badge/version-1.0.0-green.svg)
![Docker](https://img.shields.io/badge/docker-supported-blue.svg)
![Award](https://img.shields.io/badge/Award-National%20Third%20Prize-gold.svg)

🏆 **2026 年中国大学生服务外包创新创业大赛 · 国家三等奖**

**National Third Prize — 2026 China College Students' Service Outsourcing Innovation and Entrepreneurship Competition**

[English](#english) · [简体中文](#简体中文)

## English

This project was awarded the National Third Prize in the 2026 China College Students' Service Outsourcing Innovation and Entrepreneurship Competition.

Designed for automated processing of heterogeneous documents from multiple sources, the system integrates large language models (LLMs), low-code workflow orchestration, and a microservices architecture to deliver an end-to-end pipeline for document parsing, semantic information extraction, field mapping, and automated template filling.*

Upload a document and describe the information you need in plain language. The system extracts the relevant values, maps them to fields in a business template, and fills in the template for you to review.

**Example instruction**

> Extract the customer name, order number, and total amount. Enter them in the corresponding columns of the order summary.

### Key features

- **Multi-format parsing** — Read text from Word (`.docx`), Markdown (`.md`), and plain text (`.txt`) files, and extract headers and data from Excel workbooks (`.xlsx`).
- **Field mapping** — Use a large language model (LLM) such as Qwen to interpret instructions, clean up extracted values, and match source fields to template columns.
- **Visual workflows** — Edit processing steps in n8n and inspect individual node results when a task fails.
- **Containerized deployment** — Build and start the frontend, workflow orchestrator, and backend together with Docker Compose.

### Architecture

The three services communicate over a Docker bridge network. The workflow calls the configured LLM provider for tasks that require language understanding.

```mermaid
flowchart TD
    A["Streamlit"] -->|Document and instructions| B["n8n"]
    B -->|Parse documents and fill templates| C["FastAPI"]
    B -->|Interpret instructions and map fields| D["LLM provider"]
```

### Quick start

You’ll need Docker, Docker Compose, and an API key for the LLM provider used by the workflow.

#### 1. Start the services

Run the following command from the project root.

```bash
docker-compose up -d --build
```

Docker Compose builds the images, creates the service network, and starts the containers in the background. **On first launch, configure n8n before submitting a document.**

| Service | Local URL | Purpose |
| --- | --- | --- |
| n8n | [localhost:8081](http://localhost:8081) | Import workflows, configure credentials, and inspect execution logs |
| Streamlit | [localhost:8501](http://localhost:8501) | Upload documents, enter instructions, and preview results |
| FastAPI | [localhost:8000/docs](http://localhost:8000/docs) | Explore and test API endpoints in Swagger UI |

#### 2. Configure n8n

1. Open the [n8n console](http://localhost:8081) and follow the prompts to create the initial administrator account.
2. Open the workflow editor and choose **Import from File**. Import each `.json` file in `n8n_workflows/` as a separate workflow.
3. Open the LLM node in each workflow that uses one. Under **Credentials**, create or select a credential for your provider and enter the API key if needed.
4. Save and activate each workflow so it can receive requests from the frontend.

> Keep API keys in n8n credentials. Do not include them in this README, exported workflows, or other files committed to the repository.

#### 3. Try a document

Open the [Streamlit app](http://localhost:8501), upload a sample document, and enter an instruction that matches its contents. Submit the task and compare the preview with the source document. If a field is missing or incorrect, open the corresponding execution in n8n and inspect the parsing and mapping results.

### Project structure

```text
A23-Smart-Document-Processing/
├── n8n_workflows/        # Exported n8n workflows (JSON)
├── api_server.py         # FastAPI document parsing and template filling
├── new_app.py            # Streamlit user interface
├── requirements.txt      # Python dependencies
├── Dockerfile.backend    # Backend image build instructions
├── Dockerfile.frontend   # Frontend image build instructions
├── docker-compose.yml    # Service and network configuration
└── README.md             # Project overview and setup guide
```

---

## 简体中文

本项目荣获 2026 年中国大学生服务外包创新创业大赛国家三等奖。

项目面向多源异构文档的自动化处理需求，融合大语言模型、低代码工作流编排与微服务架构，实现从非结构化文档解析、语义信息提取、字段映射到业务模板自动填充的端到端处理流程。

**指令示例**

> 请提取客户名称、订单编号和订单总金额，分别填入订单汇总表的对应列。

### 核心功能

- **多格式文档解析** — 读取 Word（`.docx`）、Markdown（`.md`）和纯文本（`.txt`）文件中的文字，提取 Excel 工作簿（`.xlsx`）中的表头与数据。
- **字段提取与映射** — 借助通义千问（Qwen）等大语言模型理解用户指令、清洗提取结果，并将源文档中的字段与模板列对应起来。
- **可视化工作流** — 在 n8n 中调整处理步骤。任务出错时，可逐个查看节点的执行结果，定位问题。
- **容器化部署** — 通过 Docker Compose 统一构建并启动前端、工作流编排服务和后端。

### 系统架构

三个服务通过 Docker 桥接网络通信。需要理解自然语言指令时，n8n 工作流会调用已配置的大语言模型服务。

```mermaid
flowchart TD
    A["Streamlit 前端"] -->|提交文档和指令| B["n8n 工作流"]
    B -->|解析文档与填充模板| C["FastAPI 后端"]
    B -->|理解指令与映射字段| D["大语言模型服务"]
```

### 快速启动

请先安装 Docker 和 Docker Compose，并准备好工作流所用大语言模型服务的 API Key。

#### 1. 启动服务

在项目根目录下打开终端，执行以下命令。

```bash
docker-compose up -d --build
```

Docker Compose 会构建镜像、创建服务网络，并在后台启动容器。**首次启动后，请先完成 n8n 配置，再提交文档。**

| 服务 | 本地访问地址 | 用途 |
| --- | --- | --- |
| n8n 工作流控制台 | [localhost:8081](http://localhost:8081) | 导入工作流、配置凭证、查看执行日志 |
| Streamlit 演示界面 | [localhost:8501](http://localhost:8501) | 上传文档、输入指令、预览结果 |
| FastAPI 接口文档 | [localhost:8000/docs](http://localhost:8000/docs) | 在 Swagger UI 中查看和测试接口 |

#### 2. 初始化 n8n

1. 打开 [n8n 控制台](http://localhost:8081)，按提示创建初始管理员账号。
2. 进入工作流编辑器，选择 **Import from File**，将 `n8n_workflows/` 目录下的每个 `.json` 文件分别导入为独立的工作流。
3. 对于使用大语言模型的工作流，双击模型节点，在 **Credentials** 中创建或选择对应服务的凭证，按需填入 API Key。
4. 逐一保存并启用工作流，使其能够接收前端请求。

> 请将 API Key 保存在 n8n 凭证中，避免将密钥写入 README、导出的工作流或其他提交到仓库的文件。

#### 3. 试运行并核对结果

打开 [Streamlit 演示界面](http://localhost:8501)，上传一份示例文档，根据文档内容输入提取指令。提交任务后，对照原文核对预览结果。如果字段缺失或填错了位置，可在 n8n 中打开本次执行记录，依次检查文档解析结果和字段映射关系。

### 项目结构

```text
A23-Smart-Document-Processing/
├── n8n_workflows/        # n8n 工作流导出文件（JSON）
├── api_server.py         # FastAPI 后端，负责文档解析与模板填充
├── new_app.py            # Streamlit 前端交互界面
├── requirements.txt      # Python 依赖清单
├── Dockerfile.backend    # 后端镜像构建文件
├── Dockerfile.frontend   # 前端镜像构建文件
├── docker-compose.yml    # 服务与网络配置
└── README.md             # 项目介绍与部署指南
```
