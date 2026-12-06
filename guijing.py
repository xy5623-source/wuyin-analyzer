# -*- coding: utf-8 -*-
"""五音归经映射：调式(宫商角徵羽) → 五行/五脏/五季/五志/功效/阴阳补泻。
用法:
    python guijing.py 宫                 # 查单个调式的归经
    python guijing.py --csv 调式结果.csv # 批量：读 CNPM 的 CSV，加归经列输出
"""
import sys, csv, os
sys.stdout.reconfigure(encoding="utf-8")

GUIJING = {
    "宫": {"五行": "土", "五脏": "脾", "五季": "长夏", "五志": "思",
           "阴调": "泻脾实", "阳调": "补脾虚", "功效": "沉稳安神入脾"},
    "商": {"五行": "金", "五脏": "肺", "五季": "秋", "五志": "忧",
           "阴调": "泻肺实", "阳调": "补肺虚", "功效": "增强肺气"},
    "角": {"五行": "木", "五脏": "肝", "五季": "春", "五志": "怒",
           "阴调": "泻肝实", "阳调": "补肝虚", "功效": "疏肝解郁"},
    "徵": {"五行": "火", "五脏": "心", "五季": "夏", "五志": "喜",
           "阴调": "泻心实", "阳调": "补心虚", "功效": "欢快提神入心"},
    "羽": {"五行": "水", "五脏": "肾", "五季": "冬", "五志": "恐",
           "阴调": "泻肾实", "阳调": "补肾虚", "功效": "安神助眠"},
}

def show(mode):
    g = GUIJING[mode]
    print(f"{mode}调 → {g['五行']} · {g['五脏']}（五季 {g['五季']} · 五志 {g['五志']}）")
    print(f"  功效：{g['功效']}")
    print(f"  阴阳：阴调（{g['阴调']}）/ 阳调（{g['阳调']}）")
    print(f"  音阶：{mode} = 简谱 {'12356'[list(GUIJING).index(mode)]}")

def main():
    if len(sys.argv) < 2:
        print(__doc__)
        sys.exit(2)
    arg = sys.argv[1]
    if arg == "--csv":
        csv_in = sys.argv[2]
        csv_out = os.path.splitext(csv_in)[0] + "_归经.csv"
        with open(csv_in, encoding="utf-8-sig") as f:
            rows = list(csv.reader(f))
        header, data = rows[0], rows[1:]
        # 找"调式"列
        mi = header.index("调式") if "调式" in header else 1
        print(f"{'文件':<30}{'调式':<4}{'五行':<4}{'五脏':<4}{'功效'}")
        out_rows = [header + ["五行", "五脏", "五季", "功效", "阴调", "阳调"]]
        for r in data:
            m = r[mi]
            if m in GUIJING:
                g = GUIJING[m]
                out_rows.append(r + [g["五行"], g["五脏"], g["五季"], g["功效"],
                                     g["阴调"], g["阳调"]])
                print(f"{r[0][:28]:<30}{m:<4}{g['五行']:<4}{g['五脏']:<4}{g['功效']}")
            else:
                out_rows.append(r + ["", "", "", "", "", ""])
        with open(csv_out, "w", newline="", encoding="utf-8-sig") as f:
            csv.writer(f).writerows(out_rows)
        print(f"\n已写 {csv_out}")
    else:
        m = arg
        if m not in GUIJING:
            print(f"未知调式 '{m}'，可选：宫/商/角/徵/羽")
            sys.exit(1)
        show(m)

if __name__ == "__main__":
    main()
