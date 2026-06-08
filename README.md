# Helmet Detection Demo

基于 [SHWD](https://github.com/njvisionpower/Safety-Helmet-Wearing-Dataset) 数据集微调 YOLO26n 的安全帽检测 Demo：`hat`（戴帽）/ `person`（未戴帽人头）。  
FastAPI 上传推理 + 单页 Canvas 画框，Docker 一键部署。

## 效果

<!-- 替换为你的截图，例如 000666 多帽场景 -->
![demo screenshot](docs/screenshot.png)

## Quick Start（Docker）

**前置**：安装 [Docker](https://docs.docker.com/get-docker/) + Docker Compose。

```bash
git clone https://github.com/emmaswamn/helmet-detection-demo.git
cd helmet-detection-demo

# 1. 下载权重（见下方「权重获取」）
#    确保 weights/best.pt 存在后再 build

# 2. 构建并启动（首次 build 约 5～10 分钟）
docker compose up --build
```

浏览器打开 **http://localhost:8080**，上传图片即可查看检测框。

健康检查：

```bash
curl -s http://localhost:8080/health
```

## 权重获取

`best.pt`（约 5 MB）**不进 Git 仓库**（已在 `.gitignore` 中忽略）。

任选一种方式：

### 方式 A · GitHub Release（推荐给访客）

1. 打开本仓库 [Releases](https://github.com/emmaswamn/helmet-detection-demo/releases)
2. 下载 `best.pt` 到 `weights/` 目录

```bash
mkdir -p weights
wget -O weights/best.pt \
  https://github.com/emmaswamn/helmet-detection-demo/releases/download/v0.1.0/best.pt
```

### 方式 B · 自行训练

在训练仓按教程得到 `best.pt` 后拷贝：

```bash
cp ~/path/to/helmet_train/ultralytics/runs/detect/train/weights/best.pt \
   weights/best.pt
```

训练流程：VOC → YOLO → `yolo train`（SHWD，5 epoch 冒烟即可）。

## 本地开发（不用 Docker）

```bash
python -m venv .venv && source .venv/bin/activate
pip install -r requirements.txt

# 同样需要 weights/best.pt
uvicorn app.main:app --reload --port 8080
```

- 前端：http://localhost:8080  
- API 文档：http://localhost:8080/docs  

## API

| 方法 | 路径 | 说明 |
|------|------|------|
| `GET` | `/health` | 服务与模型状态 |
| `POST` | `/api/v1/detect` | 上传图片，`multipart` 字段 `file`；可选 `?conf=0.25` |

响应示例：

```json
{
  "detections": [
    {
      "class": "hat",
      "class_id": 0,
      "conf": 0.91,
      "xyxy": [120.5, 80.2, 200.3, 160.8]
    }
  ],
  "summary": { "hat": 5, "person": 2 }
}
```

**类名说明**：`hat` = 戴安全帽；`person` = **未戴帽的人头**（≠ COCO 全身人）。

## 项目结构

```text
helmet-detection-demo/
├── app/              # FastAPI + YOLO 推理
├── static/           # 上传页 + Canvas
├── weights/
│   ├── .gitkeep
│   └── best.pt       # 本地 / Release，不提交 git
├── Dockerfile
├── docker-compose.yml
└── requirements.txt
```

## 发布 GitHub 时怎么做

| 文件 | 是否提交 git | 说明 |
|------|--------------|------|
| 代码、`Dockerfile`、`README` | ✅ 提交 | 仓库主体 |
| `best.pt` | ❌ **不提交** | 打 Release 附件上传 |
| `.internal/` 教程 | ❌ 不提交 | 留在大仓 `helmet_train` 即可 |

**Release 步骤（一次性）**：

1. `git tag v0.1.0 && git push origin v0.1.0`
2. GitHub → Releases → Draft new release → 附上 `weights/best.pt`
3. 把 README 里 `emmaswamn` 和 Release 链接换成真实地址

## 技术栈

- [Ultralytics YOLO](https://github.com/ultralytics/ultralytics) · [FastAPI](https://fastapi.tiangolo.com/)
- 推理设备：Docker 镜像内 **CPU**（分享友好）；本机有 GPU 可直跑 `.venv`

## License

本 Demo 代码可按你的意愿选择许可证。  
依赖 [Ultralytics](https://github.com/ultralytics/ultralytics) 为 **AGPL-3.0**；若对外提供网络服务，请了解相应义务。
