# XWDTranslation 详细部署手册 (Ubuntu GPU 环境)

本手册指导你如何将项目部署到一台已安装 Ubuntu 的 GPU 服务器上。

## 1. 准备工作

### 1.1 系统检查
确保服务器已安装 NVIDIA 驱动：
```bash
nvidia-smi
```

### 1.2 安装 Docker 与工具
依次执行以下命令：
```bash
# 1. 安装基础 Docker
sudo apt update
sudo apt install docker.io docker-compose -y

# 2. 安装 NVIDIA Container Toolkit (让 Docker 识别 GPU)
curl -fsSL https://nvidia.github.io/libnvidia-container/gpgkey | sudo gpg --dearmor -o /usr/share/keyrings/nvidia-container-toolkit-keyring.gpg \
  && curl -s -L https://nvidia.github.io/libnvidia-container/stable/deb/nvidia-container-toolkit.list | \
    sed 's#deb https://#deb [signed-by=/usr/share/keyrings/nvidia-container-toolkit-keyring.gpg] https://#g' | \
    sudo tee /etc/apt/sources.list.d/nvidia-container-toolkit.list

sudo apt-get update
sudo apt-get install -y nvidia-container-toolkit

# 3. 重启 Docker 服务
sudo systemctl restart docker
```

## 2. 文件上传与放置

你可以将整个 `XWDTranslation` 文件夹打包上传到服务器的任意位置，例如 `/home/ubuntu/projects/XWDTranslation`。

### 核心目录结构要求：
```text
/home/ubuntu/projects/XWDTranslation/
├── server/               # 后端代码目录
├── page/                 # 前端代码目录
├── Dockerfile.backend    # 之前创建的后端构建脚本
├── Dockerfile.frontend   # 之前创建的前端构建脚本
├── docker-compose.yml    # 容器编排脚本 (已配置 8080 端口)
├── nginx.conf            # Nginx 配置文件
└── .env                  # 需要手动创建的环境变量文件
```

## 3. 部署步骤

### 3.1 进入项目目录
```bash
cd /home/ubuntu/projects/XWDTranslation
```

### 3.2 配置环境变量
在当前目录下创建 `.env` 文件：
```bash
nano .env
```
粘贴以下内容（替换为你的 API Key）：
```text
DASHSCOPE_API_KEY=你的阿里大模型API密钥
```

### 3.3 预下载模型 (可选但强烈建议)
如果你的 Windows 环境下已经有 `server/inference/` 目录下的模型文件，请确保它们也一起上传到了服务器，这样可以节省大量的下载时间。

### 3.4 启动服务
```bash
sudo docker-compose up --build -d
```

## 4. 访问与测试

- **访问地址**: `http://你的服务器IP:8080`
- **查看日志**: 
  - 后端: `sudo docker-compose logs -f backend`
  - 前端: `sudo docker-compose logs -f frontend`
- **停止服务**: `sudo docker-compose down`

## 5. 常见问题排查

1. **端口冲突**: 如果 8080 也被占用，请修改 `docker-compose.yml` 中的 `"8080:80"` 为其他端口（如 `"8888:80"`）。
2. **GPU 无法识别**: 运行 `docker exec -it xwd-backend nvidia-smi`。如果报错，请检查 NVIDIA Container Toolkit 是否正确安装并重启了 Docker。
3. **上传文件过大**: 默认 Nginx 配置可能限制上传大小。如果需要上传超大 PDF，可以在 `nginx.conf` 的 `server` 块中添加 `client_max_body_size 50M;`。
