# -*- coding: utf-8 -*-
"""下载 CNPM 五声调式识别模型到 models/ 目录。
用法:
    python download_models.py          # 下载主模型 vgg11_bn（339MB，0.843）
    python download_models.py --all    # 全部下载（含 shufflenet 25MB）
    python download_models.py --proxy http://127.0.0.1:7890   # 走代理（HuggingFace 国内常需代理）
"""
import sys, os, urllib.request, urllib.error

HERE = os.path.dirname(os.path.abspath(__file__))
MODELS_DIR = os.path.join(HERE, "models")
os.makedirs(MODELS_DIR, exist_ok=True)

BASE = "https://huggingface.co/ccmusic-database/CNPM/resolve/main"
MODELS = {
    "save_vgg11bn.pt": f"{BASE}/vgg11_bn_cqt_2024-12-03_03-25-52/save.pt",
    "save_shufflenet.pt": f"{BASE}/shufflenet_v2_x2_0_cqt_2024-12-02_07-02-06/save.pt",
}

def download(name, url, proxy=None):
    dst = os.path.join(MODELS_DIR, name)
    resume = os.path.getsize(dst) if os.path.exists(dst) else 0
    headers = {"User-Agent": "Mozilla/5.0"}
    if resume:
        headers["Range"] = f"bytes={resume}-"
    opener = urllib.request.build_opener()
    if proxy:
        opener = urllib.request.build_opener(
            urllib.request.ProxyHandler({"http": proxy, "https": proxy}))
    req = urllib.request.Request(url, headers=headers)
    try:
        with opener.open(req, timeout=300) as r:
            total = int(r.headers.get("Content-Length", 0)) + resume
            mode = "ab" if resume else "wb"
            done = resume
            with open(dst, mode) as f:
                while True:
                    chunk = r.read(1 << 20)
                    if not chunk:
                        break
                    f.write(chunk)
                    done += len(chunk)
                    pct = done * 100 // total if total else 0
                    print(f"\r  {name}: {done/1024/1024:.1f}/{total/1024/1024:.1f} MB ({pct}%)", end="")
        print(f"\n  ✓ {name} 下载完成")
    except Exception as e:
        print(f"\n  ✗ {name} 失败: {e}")
        return False
    return True

def main():
    args = sys.argv[1:]
    proxy = None
    if "--proxy" in args:
        proxy = args[args.index("--proxy") + 1]
    if os.environ.get("HTTPS_PROXY") and not proxy:
        proxy = os.environ["HTTPS_PROXY"]
    targets = MODELS if "--all" in args else {"save_vgg11bn.pt": MODELS["save_vgg11bn.pt"]}
    print(f"下载到: {MODELS_DIR}")
    if proxy:
        print(f"代理: {proxy}")
    ok = 0
    for name, url in targets.items():
        if download(name, url, proxy):
            ok += 1
    print(f"\n完成 {ok}/{len(targets)}。若失败，可手动下载 save.pt 放到 models/ 并重命名。")

if __name__ == "__main__":
    main()
