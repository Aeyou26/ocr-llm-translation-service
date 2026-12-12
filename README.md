# XWDTranslation（文档 OCR 翻译服务）

一个面向**发票/单据类文档**的 OCR + 大模型翻译后端服务。以 FastAPI 提供 HTTP 接口，接收上传的 PDF/图片，经 OCR 提取文本后调用大模型翻译，支持单条与批量翻译，并附带完整的 Docker 部署配置。

> 简历定位：OCR + LLM 服务化 / FastAPI 工程化 / Docker 部署

## 功能特性

- `POST` 上传文档 → 文档转图片（`pypdfium2`）→ OCR 识别（`ocr_service.py`）→ 翻译（`llm_service.py`）
- 支持文本批量翻译 `translate_batch` 与单条 `translate_text`
- `document_service.py` 处理文档解析与结果组装
- 环境变量/GPU 自检脚本：`check_env.py`、`check_gpu.py`、`download_server_models.py`
- 完整部署：`Dockerfile.backend` / `Dockerfile.frontend` / `docker-compose.yml` / `nginx.conf`

## 技术栈

| 层 | 技术 |
| --- | --- |
| 后端 | FastAPI + Uvicorn + Pydantic + CORS |
| OCR | RapidOCR / PP-OCRv4（`PP-OCRv4_mobile_rec_infer` 模型） |
| LLM | 兼容 OpenAI 接口的大模型（`llmModel/`） |
| 文档 | pypdfium2 + Pillow |
| 部署 | Docker + docker-compose + Nginx |

## 目录结构

```
XWDTranslation/
├── server/
│   ├── main.py              # FastAPI 入口（title: Smart Invoice OCR Backend）
│   ├── ocr_service.py / llm_service.py / document_service.py
│   ├── inference/           # 推理实现
│   └── test_*.py            # OCR/翻译/API 自测
├── page/                    # 前端页面
├── llmModel/ / PP-OCRv4_mobile_rec_infer/  # 模型文件
├── nginx.conf / Dockerfile.* / docker-compose.yml
├── run_server.bat / setup_env.bat / README_DEPLOY.md
└── requirements_deploy.txt
```

## 快速开始

```bash
# 本地
pip install -r server/requirements.txt
python server/main.py
# 或 Docker 部署，见 README_DEPLOY.md
docker-compose up -d
```

## 简历可用亮点

- OCR + LLM 能力封装为独立服务，接口清晰、可容器化部署
- 提供 GPU/环境自检与模型下载脚本，部署可用性高
- 前后端 + Nginx 的完整生产化结构

## 注意事项

- `uploads/`、`server/*.log`、`llmModel/` 中的配置可能含 Key 或用户数据，公开前清理
- 模型文件体积大，建议用 Git LFS 或外链，不直接入 Git
