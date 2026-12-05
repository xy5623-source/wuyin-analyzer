# 五音调式分析器 · WuYin Analyzer

**中文** | [English](README.en.md)

> 🎵 **缓解抑郁和焦虑等心理障碍，改善失眠**（相关研究）
> 用深度学习识别五音调式（宫商角徵羽），按中医五行五脏归经给音乐分型。

用深度学习模型（CNPM）识别音乐的**五音调式（宫商角徵羽）**，并映射到中医**五行五脏归经**体系。

> 输入一个音乐目录 → 输出每首的调式 + 对应脏腑 + 补泻功效。

## 特性

- 🎵 **自动识别调式**：用 CNPM 模型（ISMIR 2022）识别宫商角徵羽，主模型准确率 0.843
- 🏥 **中医归经**：调式 → 五行 → 五脏 → 阴阳（补/泻）→ 养生功效
- ⚡ **一键安装**：双击 `install.bat`，自动建环境、装依赖、下载模型
- 📊 **批量处理**：支持整目录批量分析，输出 CSV（Excel 直接开）
- 🔍 **分段采样**：长曲（>3 分钟）取多时间窗众数，比单窗口更准

## 快速开始

### 1. 安装

双击 **`install.bat`**（需 Python 3.10+ 且已加入 PATH）。它会自动：

1. 建虚拟环境 `venv/`
2. 装 PyTorch（CPU 版）+ 依赖
3. **下载 CNPM 模型**（约 339MB，到 `models/`）

> 模型下载失败？国内访问 HuggingFace 可能被墙，设置代理后重试：
> ```bat
> set HTTPS_PROXY=http://127.0.0.1:7890
> venv\Scripts\python.exe download_models.py
> ```
> 或手动下载 [save_vgg11bn.pt](https://huggingface.co/ccmusic-database/CNPM/resolve/main/vgg11_bn_cqt_2024-12-03_03-25-52/save.pt) 放到 `models/`。

### 2. 分析音乐

```bat
# 批量识别调式（短曲 <3 分钟）
venv\Scripts\python.exe cnpm_batch.py "D:\你的音乐目录" --out 结果.csv

# 分段采样（长曲 >3 分钟）
venv\Scripts\python.exe segment.py "D:\你的音乐目录" --windows 3 --out 结果.csv

# 归经映射（调式 → 五行/五脏/补泻/功效）
venv\Scripts\python.exe guijing.py --csv 结果.csv
```

输出示例：`宫 → 土 · 脾（五季长夏 · 五志思）功效：沉稳安神入脾 / 阴阳：泻脾实·补脾虚`

## 归经体系

| 调式 | 五行 | 脏腑 | 阴调（泻实） | 阳调（补虚） |
|---|---|---|---|---|
| 宫 | 土 | 脾 | 泻脾实 | 补脾虚 |
| 商 | 金 | 肺 | 泻肺实 | 补肺虚 |
| 角 | 木 | 肝 | 泻肝实 | 补肝虚 |
| 徵 | 火 | 心 | 泻心实 | 补心虚 |
| 羽 | 水 | 肾 | 泻肾实 | 补肾虚 |

配套：五季（角春/徵夏/宫长夏/商秋/羽冬）、五志（宫思/商忧/角怒/徵喜/羽恐）、音阶（宫商角徵羽 = 简谱 1 2 3 5 6）。

## 目录结构

```
├── cnpm_batch.py       # 批量识别调式（短曲）
├── segment.py          # 分段采样识别（长曲）
├── guijing.py          # 归经映射
├── download_models.py  # 下载 CNPM 模型
├── install.bat         # 一键安装
├── requirements.txt
└── models/             # 模型目录（.gitignore 忽略，安装时下载）
    └── save_vgg11bn.pt # 主模型（0.843）
```

## 注意事项

1. **m4a 先转 wav**（更快更稳）：`ffmpeg -y -i x.m4a -ar 44100 -ac 1 x.wav`
2. **长曲用 segment.py**：`cnpm_batch.py` 只取结尾 20 秒，长曲会不准。
3. **适用边界**：对「有明确旋律」的音乐（歌曲、名曲）可靠；对「氛围/疗愈音乐」（旋律弱）会退化成「宫」。
4. **中医音标 ≠ 音乐调式**：五音疗愈曲目标题里的「音」是按脏腑功效归的，本工具识别的是音乐学主音调式，两者不必然一致。

## 引用

**模型**：CNPM（Chinese National Pentatonic Modes），MIT，[HuggingFace](https://huggingface.co/ccmusic-database/CNPM)。论文 *Automatic Chinese National Pentatonic Modes Recognition Using Convolutional Neural Network*（ISMIR 2022）。本工具复现自其源码 `ccmusic-database/CNPM` 的 EvalNet + 特征流程。

**中医理论**：《周礼·春官》（五声）、《黄帝内经·素问·阴阳应象大论》（五音配五脏）、《礼记·月令》（配四时）、《史记·乐书》（通血脉）、三分损益法（伶伦作乐律）、《洪武正韵》（古音）、朱载堉《律吕精义》（十二平均律）。

## 相关文献

**临床研究（国内）**
- 赵楠 等（中国中医科学院西苑医院）. 基于情绪分类的五行音乐软件在恶性肿瘤人群中的设计与应用. **世界科学技术-中医药现代化, 2025, 27(7): 1990–1999**. DOI: 10.11842/wst.20241225002. [论文链接](https://wprim.whocc.org.cn/admin/article/articleDetail?WPRIMID=1214146&articleId=1297675)

**模型**
- [ccmusic-database/CNPM](https://huggingface.co/ccmusic-database/CNPM) —— ISMIR 2022 论文《Automatic Chinese National Pentatonic Modes Recognition Using Convolutional Neural Network》

**五音 / 音乐治疗的国际研究**
- Calamassi & Pomponi (2019). *Music tuned to 440 Hz versus 432 Hz and the health effects: a double-blind cross-over pilot study*. **Explore, 15(4), 283–290**. [DOI](https://doi.org/10.1016/j.explore.2019.04.001)
- 432 Hz 与 443 Hz 声音干预对癌症患者心血管参数的影响：随机交叉试验（2025）. [BMC Complementary Medicine and Therapies](https://link.springer.com/article/10.1186/s12906-025-04758-5)（PMID 39844155）
- 音乐家与非音乐家聆听 440/432 Hz 时的脑电活动差异（2025）. [Rast Musicology Journal](https://dergipark.org.tr/en/download/article-cite-file/1604583/type/6)
- *Healing Effects of Music, Healing Frequencies, and Binaural Beats*（2026 综述）. [Cureus](https://www.cureus.com/articles/354102)

## License

MIT
