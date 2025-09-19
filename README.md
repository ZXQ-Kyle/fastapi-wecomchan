# WeCom Message API

一个基于FastAPI的企业微信消息发送API服务，支持发送文本、图片和Markdown格式的消息。

## 功能特性

- 支持GET和POST请求发送消息
- 支持三种消息类型：文本(text)、图片(image)、Markdown(markdown)
- 使用uv作为项目管理工具
- 提供Docker部署支持

## 环境要求

- Python 3.9+ 
- uv（推荐用于依赖管理）
- Docker（可选，用于容器化部署）

## 安装指南

### 使用uv安装

1. 安装uv：
   ```bash
   pip install uv
   ```

2. 克隆项目并进入目录：
   ```bash
   git clone <项目地址>
   cd wecomm
   ```

3. 安装依赖：
   ```bash
   uv pip install -e .
   ```

## 运行服务

### 直接运行

设置环境变量并启动服务：

```bash
# 设置企业微信配置
export WECOM_CID=your_corp_id
export WECOM_SECRET=your_corp_secret
export WECOM_AID=your_agent_id

# 启动服务
uv run serve
```

### 使用Docker运行

构建并运行Docker容器：

```bash
# 构建镜像
docker build -t wecomm-api .

# 运行容器（传入环境变量）
docker run -d -p 8000:8000 \
  -e WECOM_CID=your_corp_id \
  -e WECOM_SECRET=your_corp_secret \
  -e WECOM_AID=your_agent_id \
  --name wecomm-api \
  wecomm-api
```

## API使用说明

### 发送消息接口

**URL**: `/send`

**支持方法**: GET, POST

**参数说明**:

| 参数 | 类型 | 必填 | 说明 |
|------|------|------|------|
| text | string | 是 | 消息内容，图片类型时为base64编码的图片内容 |
| type | string | 是 | 消息类型：text, image, markdown |
| touid | string | 否 | 接收者ID，默认为@all |
| secret | string | 否 | 可选的独立密钥，用于覆盖环境变量中的WECOM_SECRET |

### 示例请求

#### GET请求示例

```bash
curl "http://localhost:8000/send?text=测试消息&type=text&touid=@all"
```

#### POST请求示例

```bash
curl -X POST http://localhost:8000/send \
  -H "Content-Type: application/json" \
  -d '{"text":"测试消息","type":"text","touid":"@all"}'
```

### 健康检查接口

**URL**: `/health`

**支持方法**: GET

```bash
curl http://localhost:8000/health
```

## 环境变量配置

| 环境变量 | 说明 | 必填 |
|---------|------|------|
| WECOM_CID | 企业微信的CorpID | 是 |
| WECOM_SECRET | 企业微信的应用Secret | 是 |
| WECOM_AID | 企业微信的应用AgentID | 是 |

## 注意事项

1. 发送图片消息时，`text`参数需要提供base64编码的图片内容
2. 环境变量中的配置为默认值，可以通过接口参数`secret`覆盖
3. 确保企业微信应用已获得相应的发送权限

## License

MIT