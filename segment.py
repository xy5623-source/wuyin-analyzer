# -*- coding: utf-8 -*-
"""五音调式分段采样分析：对长曲（>3 分钟）取多个时间窗，众数定主导调式。
用法:
    python segment.py <音乐目录> [--windows 3] [--out 结果.csv]
说明: CNPM 单窗口只取结尾 20 秒，长曲会不准；本脚本取多个时间窗取众数。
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
ZH = ["宫", "商", "角", "徵", "羽"]
TMP_JPG = os.path.join(HERE, "_spec.jpg")

def build_model(m_name, save_path, cls_num=5):
    model = eval(f"torchvision.models.{m_name}(weights=None)")
    output_size = None
    for name, mod in model.named_modules():
        if ("classifier" in name) or (name == "fc") or ("head" in name):
            if isinstance(mod, nn.Linear):
                output_size = mod.in_features; break
            if isinstance(mod, nn.Sequential):
                for m in mod:
                    if isinstance(m, nn.Linear):
                        output_size = m.in_features; break
                break
    output_size = output_size or 2048
    q = (output_size / cls_num) ** 0.25
    l1, l2, l3 = int(q*cls_num), int(q*int(q*cls_num)), int(q*int(q*int(q*cls_num)))
    head = nn.Sequential(nn.Dropout(), nn.Linear(output_size, l3), nn.ReLU(True),
                         nn.Dropout(), nn.Linear(l3, l2), nn.ReLU(True),
                         nn.Dropout(), nn.Linear(l2, l1), nn.ReLU(True),
                         nn.Linear(l1, cls_num))
    if hasattr(model, "classifier"): model.classifier = head
    elif hasattr(model, "fc"): model.fc = head
    elif hasattr(model, "head"): model.head = head
    else: model.heads.head = head
    sd = torch.load(save_path, map_location="cpu", weights_only=False)
    model.load_state_dict(sd, strict=False)
    model.eval()
    return model

def predict_segment(model, y, sr):
    cqt = librosa.cqt(y=y, sr=sr)
    logc = librosa.power_to_db(np.abs(cqt)**2, ref=np.max)
    librosa.display.specshow(logc); plt.axis("off")
    plt.savefig(TMP_JPG, bbox_inches="tight", pad_inches=0.0); plt.close("all")
    t = transforms.Compose([transforms.Resize([224,224]), transforms.ToTensor(),
                            transforms.Normalize((0.5,0.5,0.5),(0.5,0.5,0.5))])
    x = t(Image.open(TMP_JPG).convert("RGB")).unsqueeze(0)
    with torch.no_grad():
        p = model(x).softmax(1)[0].tolist()
    return ZH[int(np.argmax(p))]

def main():
    if len(sys.argv) < 2:
        print(__doc__); sys.exit(2)
    music_dir = sys.argv[1]
    args = sys.argv[2:]
    n_win = 3
    out_csv = None
    if "--windows" in args:
        n_win = int(args[args.index("--windows") + 1])
    if "--out" in args:
        out_csv = args[args.index("--out") + 1]

    model_path = os.path.join(HERE, "models", "save_vgg11bn.pt")
    if not os.path.exists(model_path):
        print(f"缺少模型文件: {model_path}")
        print("请先运行: venv\\Scripts\\python.exe download_models.py")
        sys.exit(1)
    model = build_model("vgg11_bn", model_path)

    audio_exts = (".mp3", ".wav", ".m4a", ".flac", ".ogg", ".aac")
    files = sorted(f for f in glob.glob(os.path.join(music_dir, "*"))
                   if f.lower().endswith(audio_exts))
    if not files:
        print(f"目录 {music_dir} 下没找到音频"); sys.exit(1)
    print(f"共 {len(files)} 首，每首取 {n_win} 个时间窗（各 20 秒）取众数\n")

    results = []
    print(f"{'主导调式':<6}{'文件'}")
    for f in files:
        name = os.path.basename(f)
        try:
            y, sr = librosa.load(f, sr=44100, mono=True)
            dur = len(y) / sr
            cnt = Counter()
            for k in range(n_win):
                frac = (k + 1) / (n_win + 1)  # 均匀分布，避开头尾
                start = int(frac * (dur - 20)) if dur > 25 else 0
                seg = y[start*44100 : (start+20)*44100]
                if len(seg) < 44100:
                    seg = np.pad(seg, (0, 44100 - len(seg)))
                cnt[predict_segment(model, seg, sr)] += 1
            dom = cnt.most_common(1)[0][0]
            results.append((name, dom, dict(cnt)))
            print(f"{dom:<6}{name}")
        except Exception as e:
            results.append((name, "ERR", {}))
            print(f"ERR   {name}: {e}")

    all_cnt = Counter(r[1] for r in results)
    print(f"\n=== 主导调式分布（{len(results)} 首）===")
    for m in ["宫", "商", "角", "徵", "羽", "ERR"]:
        if all_cnt.get(m):
            print(f"  {m}: {all_cnt[m]}")

    if out_csv:
        with open(out_csv, "w", newline="", encoding="utf-8-sig") as f:
            w = csv.writer(f)
            w.writerow(["文件", "主导调式", "各窗分布"])
            for name, dom, dist in results:
                w.writerow([name, dom, str(dist)])
        print(f"\n结果已写入 {out_csv}")

if __name__ == "__main__":
    main()
