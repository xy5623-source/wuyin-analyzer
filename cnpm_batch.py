# -*- coding: utf-8 -*-
"""CNPM 五音调式批量识别：遍历音乐目录，输出每首的宫商角徵羽调式。
用法:
    python cnpm_batch.py <音乐目录> [--model vgg11_bn|shufflenet] [--out 结果.csv]
依赖: torch torchvision librosa matplotlib pillow（install.bat 会装好）
"""
import matplotlib
matplotlib.use("Agg")
import sys, os, glob, csv
sys.stdout.reconfigure(encoding="utf-8")
import numpy as np, torch, torch.nn as nn, librosa, librosa.display
import matplotlib.pyplot as plt
import torchvision, torchvision.transforms as transforms
from PIL import Image
from collections import Counter

HERE = os.path.dirname(os.path.abspath(__file__))
SAMPLE_RATE = 44100
ZH = ["宫", "商", "角", "徵", "羽"]
TMP_JPG = os.path.join(HERE, "_spec.jpg")

def build_model(m_name, save_path, cls_num=5):
    """照 CNPM 源码 EvalNet：torchvision 模型 → 找 output_size → 替换分类头 → load_state_dict(strict=False)"""
    model = eval(f"torchvision.models.{m_name}(weights=None)")
    output_size = None
    for name, mod in model.named_modules():
        if ("classifier" in name) or (name == "fc") or ("head" in name):
            if isinstance(mod, nn.Linear):
                output_size = mod.in_features
                break
            if isinstance(mod, nn.Sequential):
                for m in mod:
                    if isinstance(m, nn.Linear):
                        output_size = m.in_features
                        break
                break
    if output_size is None:
        output_size = 2048
    q = (output_size / cls_num) ** 0.25
    l1 = int(q * cls_num)
    l2 = int(q * int(q * cls_num))
    l3 = int(q * int(q * int(q * cls_num)))
    head = nn.Sequential(
        nn.Dropout(), nn.Linear(output_size, l3), nn.ReLU(inplace=True),
        nn.Dropout(), nn.Linear(l3, l2), nn.ReLU(inplace=True),
        nn.Dropout(), nn.Linear(l2, l1), nn.ReLU(inplace=True),
        nn.Linear(l1, cls_num))
    if hasattr(model, "classifier"):
        model.classifier = head
    elif hasattr(model, "fc"):
        model.fc = head
    elif hasattr(model, "head"):
        model.head = head
    else:
        model.heads.head = head
    sd = torch.load(save_path, map_location="cpu", weights_only=False)
    model.load_state_dict(sd, strict=False)
    model.eval()
    return model

def zero_padding(y, end):
    s = len(y)
    return np.concatenate((y, np.zeros(end - s))) if s < end else y[-end:]

def audio2cqt_jpg(path, seg_len=20):
    y, sr = librosa.load(path, sr=SAMPLE_RATE)
    y = zero_padding(y, seg_len * sr)
    cqt = librosa.cqt(y=y, sr=sr)
    log_cqt = librosa.power_to_db(np.abs(cqt) ** 2, ref=np.max)
    librosa.display.specshow(log_cqt)
    plt.axis("off")
    plt.savefig(TMP_JPG, bbox_inches="tight", pad_inches=0.0)
    plt.close("all")
    return TMP_JPG

def embed(jpg, size=224):
    t = transforms.Compose([
        transforms.Resize([size, size]), transforms.ToTensor(),
        transforms.Normalize((0.5, 0.5, 0.5), (0.5, 0.5, 0.5))])
    return t(Image.open(jpg).convert("RGB")).unsqueeze(0)

def predict(model, path):
    jpg = audio2cqt_jpg(path)
    x = embed(jpg)
    with torch.no_grad():
        p = model(x).softmax(1)[0].tolist()
    pred = int(np.argmax(p))
    return pred, p[pred], p

def main():
    if len(sys.argv) < 2:
        print(__doc__)
        sys.exit(2)
    music_dir = sys.argv[1]
    args = sys.argv[2:]
    model_name = "vgg11_bn"
    save_path = os.path.join(HERE, "models", "save_vgg11bn.pt")
    out_csv = None
    if "--model" in args:
        if args[args.index("--model") + 1] == "shufflenet":
            model_name = "shufflenet_v2_x2_0"
            save_path = os.path.join(HERE, "models", "save_shufflenet.pt")
    if "--out" in args:
        out_csv = args[args.index("--out") + 1]

    if not os.path.exists(save_path):
        print(f"缺少模型文件: {save_path}")
        extra = " --all" if model_name != "vgg11_bn" else ""
        print(f"请先运行: venv\\Scripts\\python.exe download_models.py{extra}")
        sys.exit(1)
    print(f"加载模型 {model_name} ...")
    model = build_model(model_name, save_path)

    audio_exts = (".mp3", ".wav", ".m4a", ".flac", ".ogg", ".aac")
    files = sorted(f for f in glob.glob(os.path.join(music_dir, "*"))
                   if f.lower().endswith(audio_exts))
    if not files:
        print(f"目录 {music_dir} 下没找到音频文件")
        sys.exit(1)
    print(f"共 {len(files)} 首，开始批量识别...\n")

    results = []
    print(f"{'调式':<6}{'置信度':<8}文件")
    for f in files:
        name = os.path.basename(f)
        try:
            pred, conf, p = predict(model, f)
            results.append((name, ZH[pred], conf))
            print(f"{ZH[pred]:<6}{conf:.2f}   {name}")
        except Exception as e:
            results.append((name, "ERR", 0.0))
            print(f"ERR    {name}: {e}")

    cnt = Counter(r[1] for r in results)
    print(f"\n=== 统计（{len(results)} 首）===")
    for m in ["宫", "商", "角", "徵", "羽", "ERR"]:
        if cnt.get(m):
            print(f"  {m}: {cnt[m]}")

    if out_csv:
        with open(out_csv, "w", newline="", encoding="utf-8-sig") as f:
            w = csv.writer(f)
            w.writerow(["文件", "调式", "置信度"])
            w.writerows(results)
        print(f"\n结果已写入 {out_csv}")

if __name__ == "__main__":
    main()
