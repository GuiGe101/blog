# 腾冲 · 一弧山水

24 秒，1920 × 1080，24 fps。H.264 / AAC 双声道成片。画面由 GPU 着色器、程序绘景与手绘纹理组成；配乐和声音设计原创合成。

## 文件

- `tengchong_一弧山水.mp4` — 完整成片
- `cover.jpg` — 片尾字标封面
- `film.py`、`*.glsl`、`paint.py`、`sound.py` — 可编辑的制作源文件

## 重新生成

需要 Windows、Python 3.12、可用的 OpenGL 3.3 显卡和中文字体。

```powershell
py -3.12 -m pip install -r tengchong/requirements.txt
py -3.12 tengchong/paint.py
py -3.12 tengchong/sound.py
py -3.12 tengchong/film.py 1920 tengchong_一弧山水.mp4
```

输出到 `tengchong/` 目录。`cover.jpg` 取自片尾定格。
