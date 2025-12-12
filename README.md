Angry Birds in Python
=====================

[Youtube Video](https://www.youtube.com/watch?v=B7G5JtCFepE&feature=youtu.be)

![Angry Birds Game](resources/images/angry-birds-image.png)

## 环境要求

- Python 3.7 或更高版本
- pygame 2.6.1
- pymunk 6.0.0

## 安装依赖

```bash
# 创建虚拟环境（推荐）
python -m venv .venv

# 激活虚拟环境
# Windows:
.venv\Scripts\activate
# macOS/Linux:
# source .venv/bin/activate

# 安装依赖包
pip install -r venv_requirements.txt
```

## 运行游戏

### 方法一：使用命令行
```bash
cd src
python main.py
```

### 方法二：使用批处理文件（Windows）
双击运行 `run_game.bat` 文件

### 方法三：使用Python直接运行
```bash
python src/main.py
```

## 游戏控制

### 零重力模式
- 按 `S` 键激活零重力模式
- 按 `N` 键回到正常模式

### 墙壁开关
- 按 `W` 键激活或关闭墙壁

### 游戏操作
- 鼠标左键点击并拖拽弹弓发射小鸟
- ESC 键退出游戏

## 关卡选择
- 游戏包含多个关卡
- 通关后可点击"Next"进入下一关
- 失败时可点击"Replay"重新开始

## 贡献
该项目是开源项目，欢迎贡献代码！

请帮助我们保持项目更新！非常感谢 :)
