# 虚拟环境设置说明

本项目需要特定版本的 Python 包才能正常运行。以下是设置虚拟环境的步骤：

## 环境要求
- Python 3.10 或更高版本

## 设置步骤

1. 创建虚拟环境：
   ```
   python -m venv angry-birds-env
   ```

2. 激活虚拟环境：
   - Windows:
     ```
     .\angry-birds-env\Scripts\activate
     ```

3. 升级 pip：
   ```
   python -m pip install --upgrade pip
   ```

4. 安装依赖包：
   ```
   pip install pygame==2.1.3
   pip install pymunk==6.0.0
   ```

   或者如果上述版本不兼容当前 Python 版本，可以直接安装：
   ```
   pip install pygame
   pip install pymunk==6.0.0
   ```

## 运行游戏

1. 激活虚拟环境（如果尚未激活）
2. 进入 src 目录：
   ```
   cd src
   ```
3. 运行主程序：
   ```
   python main.py
   ```

或者直接双击项目根目录下的 `run_game.bat` 文件。

## 退出虚拟环境

完成游戏后，可以通过以下命令退出虚拟环境：
```
deactivate
```