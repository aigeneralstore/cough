# 儿童咳嗽分析系统 🩺

基于 AI 的儿童咳嗽初步分析工具，使用 Claude AI 提供医疗参考建议。

## ⚠️ 重要声明

**本系统提供的分析结果仅供参考，不能替代专业医生的诊断和治疗。如有任何健康疑虑，请立即咨询专业医疗机构。本系统不对任何医疗决策负责。**

---

## 🎯 功能特点

- 📹 **视频上传**：支持多种视频格式（MP4, AVI, MOV, MKV, WebM 等）
- 🎵 **音频提取**：自动从视频中提取音频进行分析
- 🤖 **AI 分析**：使用 Claude AI 进行专业的咳嗽分析
- 📊 **详细报告**：提供可能病因、严重程度评估和就医建议
- 🏥 **家庭护理**：提供具体的家庭护理建议和预警信号
- 🖨️ **打印功能**：可打印分析结果供医生参考
- 📱 **响应式设计**：支持桌面和移动设备访问

---

## 🛠️ 技术栈

### 后端
- **Python 3.8+**
- **Flask 3.0** - Web 框架
- **Anthropic Claude API** - AI 分析
- **FFmpeg** - 音频/视频处理

### 前端
- **HTML5 / CSS3 / JavaScript**
- **原生 JavaScript** - 无额外框架依赖
- **响应式设计** - 支持移动端

---

## 📋 系统要求

- Python 3.8 或更高版本
- FFmpeg（音频提取）
- Anthropic API 密钥（用于 Claude AI）

---

## 🚀 快速开始

### 1. 克隆项目

```bash
git clone <your-repo-url>
cd cough
```

### 2. 安装 FFmpeg

**Ubuntu/Debian:**
```bash
sudo apt-get update
sudo apt-get install ffmpeg
```

**macOS:**
```bash
brew install ffmpeg
```

**Windows:**
下载并安装 [FFmpeg](https://ffmpeg.org/download.html)，并添加到系统 PATH

### 3. 安装 Python 依赖

```bash
pip install -r requirements.txt
```

或使用虚拟环境（推荐）：

```bash
python -m venv venv
source venv/bin/activate  # Windows: venv\Scripts\activate
pip install -r requirements.txt
```

### 4. 配置环境变量

复制示例配置文件：

```bash
cp .env.example .env
```

编辑 `.env` 文件，添加你的 Anthropic API 密钥：

```env
ANTHROPIC_API_KEY=your_api_key_here
```

**获取 API 密钥：**
1. 访问 [Anthropic Console](https://console.anthropic.com/)
2. 注册/登录账号
3. 创建 API 密钥
4. 复制密钥到 `.env` 文件

### 5. 运行应用

```bash
python app.py
```

应用将在 http://localhost:5000 启动

---

## 📖 使用说明

### 基本流程

1. **上传视频**
   - 点击"选择视频文件"或拖拽视频到上传区域
   - 支持的格式：MP4, AVI, MOV, MKV, WebM, FLV, WMV, M4V
   - 最大文件大小：100MB

2. **补充描述**（可选但推荐）
   - 咳嗽持续时间
   - 咳嗽特征（干咳/湿咳）
   - 伴随症状（发热、流涕等）
   - 咳嗽频率和严重程度

3. **开始分析**
   - 点击"开始分析"按钮
   - 系统会自动提取音频并使用 AI 分析
   - 分析时间约 10-30 秒

4. **查看结果**
   - 可能的病因分析
   - 严重程度评估
   - 症状特征描述
   - 就医建议
   - 家庭护理措施
   - 预警信号

5. **采取行动**
   - 打印结果供医生参考
   - 根据建议决定是否就医

### API 接口

#### 健康检查
```http
GET /api/health
```

**响应：**
```json
{
  "status": "healthy",
  "ai_available": true
}
```

#### 分析咳嗽
```http
POST /api/analyze
Content-Type: multipart/form-data
```

**参数：**
- `video` (file): 视频文件
- `description` (string): 补充描述（可选）

**响应：**
```json
{
  "success": true,
  "analysis": "分析结果文本...",
  "disclaimer": "免责声明...",
  "audio_info": {
    "duration": "5.2",
    "size": "1024000"
  }
}
```

#### 快速建议
```http
POST /api/quick-advice
Content-Type: application/json
```

**请求体：**
```json
{
  "symptoms": ["持续咳嗽", "发热", "呼吸困难"]
}
```

**响应：**
```json
{
  "success": true,
  "advice": "建议文本..."
}
```

---

## 🏗️ 项目结构

```
cough/
├── app.py                 # Flask 主应用
├── audio_processor.py     # 音频处理模块
├── ai_analyzer.py         # AI 分析模块
├── requirements.txt       # Python 依赖
├── .env.example          # 环境变量示例
├── .gitignore            # Git 忽略文件
├── README.md             # 项目文档
├── static/               # 前端静态文件
│   ├── index.html        # 主页面
│   ├── styles.css        # 样式文件
│   └── app.js           # 前端 JavaScript
└── uploads/              # 临时上传文件夹（自动创建）
```

---

## 🔧 配置选项

在 `.env` 文件中可配置以下选项：

```env
# Anthropic API Key（必需）
ANTHROPIC_API_KEY=your_api_key_here

# Flask 配置
FLASK_ENV=development
FLASK_DEBUG=True
PORT=5000

# 上传配置
MAX_VIDEO_SIZE_MB=100
UPLOAD_FOLDER=uploads
```

---

## 🚨 紧急情况指南

如出现以下症状，请立即就医：

- ❌ 呼吸困难或呼吸急促
- ❌ 嘴唇或面部发紫
- ❌ 高烧不退（超过 39°C）
- ❌ 剧烈胸痛
- ❌ 咳血或痰中带血
- ❌ 意识模糊或极度嗜睡
- ❌ 婴幼儿拒绝进食或脱水

---

## 🔒 安全和隐私

- ✅ 所有上传的文件在分析后自动删除
- ✅ 不存储任何用户数据
- ✅ 仅在本地处理视频和音频
- ✅ 只向 Anthropic API 发送文本描述（不发送音频文件）

---

## 🐛 故障排除

### FFmpeg 未找到
```bash
# 检查 FFmpeg 是否安装
ffmpeg -version

# 如未安装，请按系统类型安装
# Ubuntu: sudo apt-get install ffmpeg
# macOS: brew install ffmpeg
```

### API 密钥错误
```
确保在 .env 文件中正确设置了 ANTHROPIC_API_KEY
API 密钥格式：sk-ant-xxx...
```

### 文件上传失败
```
检查文件大小是否超过 100MB
检查文件格式是否支持
确保有足够的磁盘空间
```

### 端口被占用
```bash
# 更改端口号
export PORT=5001
python app.py
```

---

## 📝 开发说明

### 本地开发

```bash
# 克隆项目
git clone <your-repo-url>
cd cough

# 创建虚拟环境
python -m venv venv
source venv/bin/activate

# 安装依赖
pip install -r requirements.txt

# 配置环境变量
cp .env.example .env
# 编辑 .env 添加 API 密钥

# 运行开发服务器
python app.py
```

### 添加新功能

1. **后端 API**：在 `app.py` 中添加新路由
2. **音频处理**：在 `audio_processor.py` 中扩展功能
3. **AI 分析**：在 `ai_analyzer.py` 中修改提示词或添加新方法
4. **前端界面**：修改 `static/` 目录下的文件

---

## 🤝 贡献指南

欢迎贡献！请遵循以下步骤：

1. Fork 项目
2. 创建特性分支 (`git checkout -b feature/AmazingFeature`)
3. 提交更改 (`git commit -m 'Add some AmazingFeature'`)
4. 推送到分支 (`git push origin feature/AmazingFeature`)
5. 开启 Pull Request

---

## 📄 许可证

本项目仅供教育和参考用途。不得用于商业用途或作为医疗诊断工具。

---

## 📞 联系方式

如有问题或建议，请通过以下方式联系：

- 提交 Issue: [GitHub Issues](your-repo-issues-url)
- 邮件: your-email@example.com

---

## 🙏 致谢

- [Anthropic](https://www.anthropic.com/) - 提供 Claude AI API
- [Flask](https://flask.palletsprojects.com/) - Web 框架
- [FFmpeg](https://ffmpeg.org/) - 音视频处理

---

## ⚖️ 免责声明

**重要提醒：**

本系统是一个教育和研究项目，旨在展示 AI 在医疗辅助领域的应用可能性。

- ❌ 本系统**不是**医疗设备
- ❌ 本系统**不能**替代医生诊断
- ❌ 本系统**不应**作为治疗决策的唯一依据
- ✅ 所有医疗决策应由专业医疗人员做出
- ✅ 如有健康疑虑，请立即咨询医生

使用本系统表示您已理解并同意上述声明。

---

**祝健康平安！** 🌟
