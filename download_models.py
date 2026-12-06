# -*- coding: utf-8 -*-
"""下载 CNPM 五声调式识别模型到 models/ 目录。
用法:
    python download_models.py          # 下载主模型 vgg11_bn（339MB，0.843）
    python download_models.py --all    # 全部下载（含 shufflenet 25MB）
    python download_models.py --proxy http://127.0.0.1:7890   # 走代理（HuggingFace 国内常需代理）
退出码: 0 = 全部成功（或已存在且大小正确）；1 = 有失败，install.bat 依赖它判断
"""
import sys, os, urllib.request, urllib.error

HERE = os.path.dirname(os.path.abspath(__file__))
MODELS_DIR = os.path.join(HERE, "models")
os.makedirs(MODELS_DIR, exist_ok=True)

BASE = "https://huggingface.co/ccmusic-database/CNPM/resolve/main"
# 名称: (URL, 期望字节数)。HF 会 302 到 CDN 的签名地址，大小以 Content-Length 为准。
MODELS = {
    "save_vgg11bn.pt": (f"{BASE}/vgg11_bn_cqt_2024-12-03_03-25-52/save.pt", 339256458),
    "save_shufflenet.pt": (f"{BASE}/shufflenet_v2_x2_0_cqt_2024-12-02_07-02-06/save.pt", 25409966),
}


def human(n):
    return f"{n/1024/1024:.1f} MB"


def download(name, url, expected, proxy=None):
    dst = os.path.join(MODELS_DIR, name)
    if os.path.exists(dst) and os.path.getsize(dst) == expected:
        print(f"  \u2713 {name} 已存在（{human(expected)}），跳过")
        return True

    resume = os.path.getsize(dst) if os.path.exists(dst) else 0
    headers = {"User-Agent": "Mozilla/5.0"}
    if resume:
        headers["Range"] = f"bytes={resume}-"
    handler = urllib.request.ProxyHandler({"http": proxy, "https": proxy}) if proxy else urllib.request.ProxyHandler()
    opener = urllib.request.build_opener(handler)
    req = urllib.request.Request(url, headers=headers)
    try:
        with opener.open(req, timeout=300) as r:
            status = getattr(r, "status", 200)
            partial = status == 206
            if resume and not partial:
                print(f"  服务器未按 Range 返回（{status}），从头下载")
                resume = 0
            total = int(r.headers.get("Content-Length") or 0) + (resume if partial else 0)
            done = resume if partial else 0
            with open(dst, "ab" if partial else "wb") as f:
                while True:
                    chunk = r.read(1 << 20)
                    if not chunk:
                        break
                    f.write(chunk)
                    done += len(chunk)
                    pct = done * 100 // total if total else 0
                    print(f"\r  {name}: {human(done)}/{human(total)} ({pct}%)", end="")
        print()
    except Exception as e:
        print(f"\n  \u2717 {name} 失败: {e}")
        return False

    size = os.path.getsize(dst)
    if size != expected:
        print(f"  \u2717 {name} 大小不对: {size} 字节，期望 {expected}（已保留，重跑会续传）")
        return False
    print(f"  \u2713 {name} 下载完成（{human(size)}）")
    return True


def main():
    args = sys.argv[1:]
    proxy = None
    if "--proxy" in args:
        proxy = args[args.index("--proxy") + 1]
    elif os.environ.get("HTTPS_PROXY"):
        proxy = os.environ["HTTPS_PROXY"]
    targets = MODELS if "--all" in args else {"save_vgg11bn.pt": MODELS["save_vgg11bn.pt"]}
    print(f"下载到: {MODELS_DIR}")
    if proxy:
        print(f"代理: {proxy}")
    failed = [n for n, (u, s) in targets.items() if not download(n, u, s, proxy)]
    print()
    if failed:
        print(f"失败 {len(failed)}/{len(targets)}：{', '.join(failed)}")
        print("可重跑续传，或手动下载 save.pt 改名后放进 models/。")
        return 1
    print(f"完成 {len(targets)}/{len(targets)}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
