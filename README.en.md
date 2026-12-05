# WuYin Analyzer · 五音调式分析器

> 🎵 **Relief for depression, anxiety and other psychological disorders, and insomnia** (related research)
> Deep-learning recognition of WuYin modes (Gong/Shang/Jue/Zhi/Yu), mapped to the TCM Wu Xing / Wu Zang gui-jing system.

Recognize the **WuYin (five-tone) mode** of music — **Gong, Shang, Jue, Zhi, Yu** — with a deep-learning model (CNPM), and map it to the **Wu Xing (five phases) / Wu Zang (five organs) gui-jing (channel attribution)** system of Traditional Chinese Medicine.

> Point it at a music folder → get each track's mode + its corresponding organ + tonifying/draining effect.

## Features

- 🎵 **Automatic mode recognition**: CNPM model (ISMIR 2022) identifies Gong/Shang/Jue/Zhi/Yu; main model accuracy 0.843
- 🏥 **TCM gui-jing mapping**: mode → Wu Xing → Wu Zang → Yin/Yang (drain/tonify) → health effect
- ⚡ **One-click install**: double-click `install.bat` — env, deps and model are set up automatically
- 📊 **Batch processing**: analyze a whole folder, export CSV (opens in Excel)
- 🔍 **Segmented sampling**: long tracks (>3 min) use multiple time windows, more reliable than a single window

## Quick Start

### 1. Install

Double-click **`install.bat`** (requires Python 3.10+ on PATH). It will:

1. Create a virtual environment `venv/`
2. Install PyTorch (CPU) + dependencies
3. **Download the CNPM model** (~339 MB) into `models/`

> If the download fails, manually download [save_vgg11bn.pt](https://huggingface.co/ccmusic-database/CNPM/resolve/main/vgg11_bn_cqt_2024-12-03_03-25-52/save.pt) and put it in `models/`.

### 2. Analyze music

```bat
# Batch mode recognition (short tracks <3 min)
venv\Scripts\python.exe cnpm_batch.py "D:\your\music\folder" --out result.csv

# Segmented sampling (long tracks >3 min)
venv\Scripts\python.exe segment.py "D:\your\music\folder" --windows 3 --out result.csv

# Gui-jing mapping (mode → Wu Xing / Wu Zang / tonify-drain / effect)
venv\Scripts\python.exe guijing.py --csv result.csv
```

Example output: `Gong → Tu (Earth) · Pi (Spleen) [season: Long Summer · emotion: Si] effect: calms the Shen, settles the Pi / Yin-Yang: drain Pi-shi · tonify Pi-xu`

## The Gui-jing System

Five tones × Yin/Yang = ten attributions, mapped to the Wu Zang (five organs):

| Mode | Wu Xing | Wu Zang | Yin (drain shi) | Yang (tonify xu) |
|---|---|---|---|---|
| Gong | Tu (Earth) | Pi (Spleen) | drain Pi shi | tonify Pi xu |
| Shang | Jin (Metal) | Fei (Lung) | drain Fei shi | tonify Fei xu |
| Jue | Mu (Wood) | Gan (Liver) | drain Gan shi | tonify Gan xu |
| Zhi | Huo (Fire) | Xin (Heart) | drain Xin shi | tonify Xin xu |
| Yu | Shui (Water) | Shen (Kidney) | drain Shen shi | tonify Shen xu |

Also: Wu Ji (five seasons: Jue-Spring, Zhi-Summer, Gong-Long Summer, Shang-Autumn, Yu-Winter), Wu Zhi (five emotions: Gong-Si, Shang-You, Jue-Nu, Zhi-Xi, Yu-Kong), scale (Gong/Shang/Jue/Zhi/Yu = numbered notation 1 2 3 5 6).

## Directory

```
├── cnpm_batch.py       # batch mode recognition (short tracks)
├── segment.py          # segmented sampling (long tracks)
├── guijing.py          # gui-jing mapping
├── download_models.py  # download the CNPM model
├── install.bat         # one-click installer
├── requirements.txt
└── models/             # model dir (.gitignore'd, downloaded at install)
    └── save_vgg11bn.pt # main model (0.843)
```

## Notes

1. **Convert m4a to wav first** (faster & more stable): `ffmpeg -y -i x.m4a -ar 44100 -ac 1 x.wav`
2. **Use segment.py for long tracks**: `cnpm_batch.py` only takes the last 20 s; long tracks will be off.
3. **Applicability**: reliable for music with a clear melody (songs, famous tunes); for ambient/healing music (weak melody) it collapses to "Gong".
4. **TCM tone labels ≠ musical mode**: the "tone" in Wuyin-therapy track titles is classified by organ/effect; this tool recognizes the musicological tonic mode. The two do not always agree.

## References

**Clinical study (China)**
- Zhao N, et al. (Xiyuan Hospital, China Academy of Chinese Medical Sciences). *Design and application of a five-element music software based on emotion classification in malignant tumor population*. World Science and Technology-Modernization of Traditional Chinese Medicine, 2025, 27(7): 1990–1999. DOI: 10.11842/wst.20241225002. [Paper](https://wprim.whocc.org.cn/admin/article/articleDetail?WPRIMID=1214146&articleId=1297675)

**Model**
- [ccmusic-database/CNPM](https://huggingface.co/ccmusic-database/CNPM) — *Automatic Chinese National Pentatonic Modes Recognition Using Convolutional Neural Network* (ISMIR 2022). This tool reproduces the EvalNet + feature pipeline from its source.

**International research on five-tone / music therapy**
- Calamassi & Pomponi (2019). *Music tuned to 440 Hz versus 432 Hz and the health effects: a double-blind cross-over pilot study*. **Explore, 15(4), 283–290**. [DOI](https://doi.org/10.1016/j.explore.2019.04.001)
- Sound interventions tuned to 432 Hz vs 443 Hz on cardiovascular parameters in cancer patients: a randomized cross-over trial (2025). [BMC Complementary Medicine and Therapies](https://link.springer.com/article/10.1186/s12906-025-04758-5) (PMID 39844155)
- Brain electrical activity differences between musicians and non-musicians listening to 440/432 Hz (2025). [Rast Musicology Journal](https://dergipark.org.tr/en/download/article-cite-file/1604583/type/6)
- *Healing Effects of Music, Healing Frequencies, and Binaural Beats* (2026 review). [Cureus](https://www.cureus.com/articles/354102)

**TCM classics**: *Zhou Li* (Five Tones), *Huangdi Neijing · Suwen* (tones ↔ organs), *Liji · Yueling* (tones ↔ seasons), *Shiji · Yueshu* (music moves blood and spirit), Sanfen Sunyi law (Ling Lun), *Hongwu Zhengyun* (ancient pronunciation), Zhu Zaiyu's *Lülü Jingyi* (twelve-tone equal temperament).

## License

MIT
