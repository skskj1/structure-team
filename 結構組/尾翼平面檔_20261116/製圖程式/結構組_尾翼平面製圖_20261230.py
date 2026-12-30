"""新尾翼平面檔：1:1 公釐 DXF 與 PNG 預覽。
幾何來源：尾翼最佳化 .ork（trapezoidfinset 碳纖尾翼*4）與尾翼設計與分析報告 2026-11-16。
2026-12-30 ◆CC 加註 0° 纖維沿翼展的箭頭與文字，外形不變。
座標：x 沿箭體軸向（0 = 翼根前緣，往箭尾為正），y 沿翼展（0 = 箭體外表面）。
"""
import sys
from pathlib import Path
import ezdxf
import matplotlib
matplotlib.use("Agg")
matplotlib.rcParams["axes.unicode_minus"] = False
import matplotlib.pyplot as plt

CR, CT, SPAN, SWEEP, TAB_H, TAB_L, T = 200.0, 70.0, 115.0, 90.0, 12.0, 200.0, 3.13
out = Path(sys.argv[1])
out.mkdir(parents=True, exist_ok=True)

outline = [(0, -TAB_H), (TAB_L, -TAB_H), (CR, 0), (SWEEP + CT, SPAN), (SWEEP, SPAN), (0, 0)]
# 嵌入段長度等於根弦，外形在 x=200 由 (200,-12) 直上到 (200,0)
assert TAB_L == CR

doc = ezdxf.new("R2010", setup=True)
doc.units = ezdxf.units.MM
doc.header["$INSUNITS"] = 4
for name, color, lt in [("CUT", 7, "CONTINUOUS"), ("BODY_SURFACE", 1, "DASHED"),
                        ("DIM", 3, "CONTINUOUS"), ("NOTE", 2, "CONTINUOUS")]:
    doc.layers.add(name, color=color, linetype=lt)
msp = doc.modelspace()
msp.add_lwpolyline(outline, close=True, dxfattribs={"layer": "CUT"})
msp.add_line((0, 0), (CR, 0), dxfattribs={"layer": "BODY_SURFACE", "ltscale": 0.3})

def hdim(p1, p2, y):
    msp.add_linear_dim(base=(0, y), p1=p1, p2=p2, angle=0, dimstyle="EZDXF",
                       dxfattribs={"layer": "DIM"}, override={"dimtxt": 3.5, "dimasz": 2.5}).render()
def vdim(p1, p2, x):
    msp.add_linear_dim(base=(x, 0), p1=p1, p2=p2, angle=90, dimstyle="EZDXF",
                       dxfattribs={"layer": "DIM"}, override={"dimtxt": 3.5, "dimasz": 2.5}).render()
hdim((0, -TAB_H), (CR, -TAB_H), -27)          # 根弦 200
hdim((SWEEP, SPAN), (SWEEP + CT, SPAN), SPAN + 12)  # 梢弦 70
hdim((0, 0), (SWEEP, SPAN), SPAN + 24)        # 後掠 90
vdim((CR, 0), (SWEEP + CT, SPAN), CR + 15)    # 翼展 115
vdim((CR, -TAB_H), (CR, 0), CR + 30)          # 嵌入段 12
notes = ["NEW FIN x4, CARBON, t=3.13 mm (26 plies)", "UNITS mm, SCALE 1:1",
         "DASHED = BODY TUBE SURFACE, TAB 12 mm INSIDE",
         "0 DEG FIBER = SPANWISE (Y AXIS, ROOT TO TIP), NOT ALONG CHORD",
         "LAYUP [(-45/45)3/0_3/90/0/90_2]s, 26 PLIES", "M5 HOLES NOT DEFINED - TBD"]
for i, s in enumerate(notes):
    msp.add_text(s, height=3.5, dxfattribs={"layer": "NOTE"}).set_placement((0, -45 - i * 6))
# 0 度纖維方向箭頭（沿翼展，翼根往翼尖）；NOTE 圖層，不是切割線
AX, A0, A1 = 125.0, 20.0, 90.0
msp.add_line((AX, A0), (AX, A1), dxfattribs={"layer": "NOTE"})
for dx in (-4, 4):
    msp.add_line((AX, A1), (AX + dx, A1 - 9), dxfattribs={"layer": "NOTE"})
msp.add_text("0 DEG FIBER", height=5, dxfattribs={"layer": "NOTE", "rotation": 90}).set_placement((AX - 4, A0 + 6))
dxf_path = out / "結構組_尾翼平面_20261230.dxf"
doc.saveas(dxf_path)

# 預覽
fig, ax = plt.subplots(figsize=(8, 6))
xs, ys = zip(*(outline + [outline[0]]))
ax.plot(xs, ys, "k-", lw=1.5, label="切割外形")
ax.plot([0, CR], [0, 0], "r--", lw=1, label="箭體外表面")
for (x, y), s in [((CR / 2, -TAB_H - 8), "根弦 200"), ((SWEEP + CT / 2, SPAN - 8), "梢弦 70"),
                  ((SWEEP / 2 - 18, SPAN / 2 + 5), "後掠 90"), ((CR - 5, SPAN / 2), "翼展 115"),
                  ((CR + 3, -TAB_H / 2 - 2), "嵌入 12")]:
    ax.text(x, y, s, ha="center", fontsize=10)
ax.annotate("", xy=(AX, A1), xytext=(AX, A0), arrowprops=dict(arrowstyle="-|>,head_width=.5,head_length=.9", color="#1f5fa8", lw=4))
ax.text(AX - 7, (A0 + A1) / 2, "0° 纖維沿翼展", rotation=90, ha="center", va="center", fontsize=13, color="#1f5fa8", weight="bold")
ax.set_ylim(-25, 130)
ax.set_aspect("equal"); ax.grid(alpha=.3); ax.set_xlabel("mm"); ax.set_ylabel("mm")
ax.set_title("新尾翼平面（板厚 3.13 mm，4 片）")
ax.legend(loc="upper right")
plt.rcParams["font.sans-serif"] = ["Microsoft JhengHei"]
for t in ax.texts + [ax.title]: t.set_fontname("Microsoft JhengHei")
for t in ax.get_legend().get_texts(): t.set_fontname("Microsoft JhengHei")
fig.tight_layout(); fig.savefig(out / "結構組_尾翼平面預覽_20261230.png", dpi=150)

# 驗算
area = (CR + CT) / 2 * SPAN + TAB_L * TAB_H
print(f"DXF {dxf_path}")
print(f"外露面積 {(CR+CT)/2*SPAN:.0f} mm2，含嵌入段 {area:.0f} mm2，單片體積 {area*T/1000:.1f} cm3")
