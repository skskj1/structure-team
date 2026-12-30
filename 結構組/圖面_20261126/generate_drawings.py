import os
import re
import argparse
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
import matplotlib.patches as patches
from matplotlib.textpath import TextPath
from matplotlib.font_manager import FontProperties
from matplotlib.transforms import Affine2D
import numpy as np

plt.rcParams['font.sans-serif'] = ['Microsoft JhengHei', 'SimHei', 'DejaVu Sans']
plt.rcParams['axes.unicode_minus'] = False

DEFAULT_CLOUD_DIR = r"G:\我的雲端硬碟\Workspace\火箭競賽\結構組\圖面_20261126"
OUT_DIR = DEFAULT_CLOUD_DIR
REV = '構型 V11｜2026-12-27 重繪｜數值為分析或設計值，未實測'


def save(fig, name):
    fig.canvas.draw()
    for ax in fig.axes:  # 標題比例依實際版面計算，以原尺寸列印為準
        w_mm = ax.get_window_extent().width / fig.dpi * 25.4
        scale = (ax.get_xlim()[1] - ax.get_xlim()[0]) / w_mm
        title = re.sub(r'比例 1:[0-9.]+ \([^)]*\)', f'比例約 1:{scale:.1f}（原尺寸列印）', ax.get_title(loc='left'))
        ax.set_title(title, fontsize=12, fontweight='bold', loc='left', pad=16, color='#0F172A')
        print(name, title.split('|')[-1].strip())
    fig.text(0.995, 0.004, REV, ha='right', va='bottom', fontsize=7.5, color='#475569')
    fig.savefig(os.path.join(OUT_DIR, name), dpi=300)
    plt.close(fig)


def real_text(ax, text, x, y, height, rot=0, color='#0F172A', font=None):
    """以真實 mm 尺寸畫字（字高 height，中心 x, y），回傳未旋轉的字寬。"""
    tp = TextPath((0, 0), text, size=100, prop=FontProperties(fname=font) if font and os.path.exists(font)
                  else FontProperties(family='DejaVu Sans', weight='bold'))
    b = tp.get_extents()
    k = height / b.height
    t = Affine2D().translate(-(b.x0 + b.x1) / 2, -(b.y0 + b.y1) / 2).scale(k).rotate_deg(rot).translate(x, y)
    ax.add_patch(patches.PathPatch(t.transform_path(tp), fc=color, ec='none', zorder=7))
    return b.width * k


def add_title_and_scale(ax, code, title, subtitle, scale_text, bar_len_mm, bar_x, bar_y):
    ax.set_aspect('equal', adjustable='box')
    ax.set_title(f"[{code}] {title}  |  {scale_text}", fontsize=12, fontweight='bold', loc='left', pad=16, color='#0F172A')
    if subtitle:
        ax.text(0.0, 1.015, subtitle, transform=ax.transAxes, fontsize=8.5, color='#475569', va='bottom')
    # Draw graphical scale bar in true mm coordinates
    h = max(4.0, bar_len_mm * 0.03)
    ax.add_patch(patches.Rectangle((bar_x, bar_y), bar_len_mm / 2, h, fc='#0F172A', ec='#0F172A', lw=0.8))
    ax.add_patch(patches.Rectangle((bar_x + bar_len_mm / 2, bar_y), bar_len_mm / 2, h, fc='#FFFFFF', ec='#0F172A', lw=0.8))
    ax.text(bar_x, bar_y - h * 0.6, '0', ha='center', va='top', fontsize=7.5, color='#0F172A')
    ax.text(bar_x + bar_len_mm / 2, bar_y - h * 0.6, f'{bar_len_mm // 2}', ha='center', va='top', fontsize=7.5, color='#0F172A')
    ax.text(bar_x + bar_len_mm, bar_y - h * 0.6, f'{bar_len_mm} mm', ha='center', va='top', fontsize=7.5, fontweight='bold', color='#0F172A')
    ax.text(bar_x + bar_len_mm / 2, bar_y + h * 1.4, f'比例尺 (True Scale, X:Y = 1:1)', ha='center', va='bottom', fontsize=7.5, color='#0F172A')


def draw_dim(ax, x1, y1, x2, y2, text, offset=0, color='#DC2626', fontsize=8, vertical=False):
    if not vertical:
        ym = y1 + offset
        ax.plot([x1, x1], [y1, ym], color=color, lw=0.7, ls=':')
        ax.plot([x2, x2], [y2, ym], color=color, lw=0.7, ls=':')
        ax.annotate('', xy=(x1, ym), xytext=(x2, ym),
                    arrowprops=dict(arrowstyle='<->', color=color, lw=1.0))
        ax.text((x1 + x2) / 2, ym + (8 if offset >= 0 else -14), text,
                ha='center', va='bottom' if offset >= 0 else 'top', fontsize=fontsize, color=color,
                bbox=dict(boxstyle='round,pad=0.15', fc='white', ec='none', alpha=0.85))
    else:
        xm = x1 + offset
        ax.plot([x1, xm], [y1, y1], color=color, lw=0.7, ls=':')
        ax.plot([x2, xm], [y2, y2], color=color, lw=0.7, ls=':')
        ax.annotate('', xy=(xm, y1), xytext=(xm, y2),
                    arrowprops=dict(arrowstyle='<->', color=color, lw=1.0))
        ax.text(xm + (10 if offset >= 0 else -10), (y1 + y2) / 2, text,
                ha='left' if offset >= 0 else 'right', va='center', fontsize=fontsize, color=color,
                bbox=dict(boxstyle='round,pad=0.15', fc='white', ec='none', alpha=0.85))


# 1. SYS.14 全長圖 (True Scale ~1:9)
def make_01():
    fig, ax = plt.subplots(figsize=(16, 4.8), dpi=300)
    z_nc = np.linspace(0, 179, 60)
    r_nc = 77 * (z_nc / 179) ** 0.75
    ax.fill_between(z_nc, -r_nc, r_nc, color='#E2E8F0', ec='#1E293B', lw=1.3)
    segs = [
        (179, 612, '#DBEAFE', '航電＋CO$_2$ 釋放機構\n433'),
        (612, 912, '#FEF3C7', '傘艙\n300'),
        (912, 1912, '#DCFCE7', '任務酬載+空腔段\n1,000 mm'),
        (1912, 2872, '#FEE2E2', '發動機段\n960 mm'),
    ]
    for z0, z1, col, lbl in segs:
        ax.add_patch(patches.Rectangle((z0, -77), z1 - z0, 154, fc=col, ec='#1E293B', lw=1.3))
        ax.text((z0 + z1) / 2, 0, lbl, ha='center', va='center', fontsize=8, fontweight='bold', color='#1E293B')
    ax.add_patch(patches.Polygon([[2672, 77], [2762, 192], [2832, 192], [2872, 77]], fc='#334155', ec='#0F172A', lw=1.1))
    ax.add_patch(patches.Polygon([[2672, -77], [2762, -192], [2832, -192], [2872, -77]], fc='#334155', ec='#0F172A', lw=1.1))
    draw_dim(ax, 0, 77, 2872, 77, '全箭總長 2,872.0 mm (< 3,500 mm 規範上限，合格)', offset=170)
    draw_dim(ax, 0, -77, 179, -77, '179', offset=-85)
    draw_dim(ax, 179, -77, 612, -77, '433', offset=-85)
    draw_dim(ax, 612, -77, 912, -77, '300', offset=-85)
    draw_dim(ax, 912, -77, 1912, -77, '1,000', offset=-85)
    draw_dim(ax, 1912, -77, 2872, -77, '960', offset=-85)
    draw_dim(ax, 1000, -77, 1000, 77, 'OD 154.0 mm', offset=110, vertical=True)
    ax.set_xlim(-120, 3050)
    ax.set_ylim(-380, 360)
    ax.set_xlabel('軸向座標 Z (mm，鼻錐尖端 Z=0)')
    ax.set_ylabel('徑向 R (mm)')
    ax.grid(True, ls=':', alpha=0.4)
    add_title_and_scale(ax, 'SYS.14', '2027 台灣盃 3K 火箭全箭全長圖（V11）',
                        '單位：mm | 箭體外徑 154.0 mm / 內徑 150.0 mm GFRP | 尾翼 200-70-115-90 mm | 隊伍編號 311',
                        '比例 1:9 (實物等比)', 400, 50, -320)
    plt.tight_layout(rect=[0, 0.025, 1, 1])
    save(fig, '01_SYS14_全長圖.png')


# 2. SYS.4 內部配置圖 (True Scale ~1:9; 2026-12-20 不密封酬載艙＋2xØ4.0 mm 洩壓孔改版)
def make_02():
    fig, ax = plt.subplots(figsize=(16, 5.2), dpi=300)
    z_nc = np.linspace(0, 179, 50)
    r_nc = 77 * (z_nc / 179) ** 0.75
    ax.fill_between(z_nc, -r_nc, r_nc, color='#94A3B8', ec='k', lw=1.4)  # 錐身壁厚 4 mm
    ax.fill_between(z_nc, -np.clip(r_nc - 4, 0, None), np.clip(r_nc - 4, 0, None), color='#FFFFFF', ec='none')
    ax.add_patch(patches.Rectangle((179, -77), 2693, 154, fc='none', ec='k', lw=1.4))
    ax.add_patch(patches.Rectangle((179, -75), 2693, 150, fc='#F8FAFC', ec='#64748B', lw=0.6, ls='--'))
    items = [
        (179, 379, 69, '#93C5FD', '航電'),
        (385, 399, 75, '#475569', ''),
        (399, 533, 68, '#FCA5A5', 'CO$_2$\n釋放機構'),
        (612, 912, 72, '#FDE68A', 'Ø2.32m主傘+Ø1.10m阻力傘'),
        (989, 999, 75, '#334155', ''),
        (1149, 1151, 75, '#334155', ''),
        (1151, 1916, 74, '#E0E7FF', 'PU-817 發泡 AB 膠 (空腔 13.10 L)'),
        (1918, 2878, 57, '#FDA4AF', 'Pioneer-10K 公版發動機 (15.30 kg)'),
    ]
    for z0, z1, r, col, lbl in items:
        ax.add_patch(patches.Rectangle((z0, -r), z1 - z0, 2 * r, fc=col, ec='#334155', lw=0.7, alpha=0.88))
        if lbl:
            ax.text((z0 + z1) / 2, 0, lbl, ha='center', va='center', fontsize=7, fontweight='bold', color='#0F172A')
    for y0 in (70.25, -74.75):  # 鼻錐肩部壁厚 4.5 mm
        ax.add_patch(patches.Rectangle((179, y0), 78, 4.5, fc='#94A3B8', ec='k', lw=0.7))
    # Nosecone ballast 0.60 kg (steel/brass, CG at Z=100 mm; block size schematic)
    ax.add_patch(patches.Rectangle((80, -24), 40, 48, fc='#E2E8F0', ec='#334155', lw=1.0, ls='--', zorder=5))
    # 天線：鼻錐內、航電前方（隊長 2026-12-27；尺寸與位置未定，示意）
    ax.plot([140, 179], [0, 0], color='#7C3AED', lw=2.2, zorder=6)
    ax.plot([140, 140], [-22, 22], color='#7C3AED', lw=2.2, zorder=6)
    ax.annotate('天線（鼻錐內，位置示意）', xy=(145, -22), xytext=(400, -165), ha='center', fontsize=7.5, fontweight='bold',
                color='#6D28D9', arrowprops=dict(arrowstyle='->', color='#7C3AED'))
    ax.annotate('配重（不一定會加，實秤後定）\nV11 分析用 0.60 kg、Z=100', xy=(100, -24), xytext=(110, -225), ha='center', fontsize=7.2,
                fontweight='bold', color='#334155', arrowprops=dict(arrowstyle='->', color='#334155'))
    # Non-sealed payload bay (Z=999..1149, ID 150 mm) with 3 independent waterproof boxes
    ax.add_patch(patches.Rectangle((999, -75), 150, 150, fc='#ECFDF5', ec='#059669', lw=0.8, ls='--', alpha=0.55))
    ax.add_patch(patches.Rectangle((1009, 22), 130, 38, fc='#FDBA74', ec='#9A3412', lw=0.8, alpha=0.92))
    ax.text(1074, 41, '公版 GPS', ha='center', va='center', fontsize=6.0, fontweight='bold', color='#7C2D12')
    ax.add_patch(patches.Rectangle((1034, -15), 80, 30, fc='#86EFAC', ec='#166534', lw=0.8, alpha=0.92))
    ax.text(1074, 0, 'POF 板', ha='center', va='center', fontsize=6.0, fontweight='bold', color='#14532D')
    ax.add_patch(patches.Rectangle((1029, -46), 90, 30, fc='#C4B5FD', ec='#5B21B6', lw=0.8, alpha=0.92))
    ax.text(1074, -31, '電池', ha='center', va='center', fontsize=6.0, fontweight='bold', color='#4C1D95')
    # 2xØ4.0 mm vent/drain holes at Z=1,074 mm on payload bay shell
    ax.plot([1074, 1074], [76, -76], 'o', color='#DC2626', ms=4.2, zorder=6)
    # Engine bay annular PU-817 AB foam (5.00 L)
    ax.add_patch(patches.Rectangle((1918, 57), 657, 18, fc='#E0E7FF', ec='#4338CA', lw=0.6, alpha=0.85))
    ax.add_patch(patches.Rectangle((1918, -75), 657, 18, fc='#E0E7FF', ec='#4338CA', lw=0.6, alpha=0.85))
    ax.annotate('自印 PA6-GF 鼻錐 約 0.423 kg EST\n錐身 4 mm、肩部 4.5 mm×78 mm、8×M3', xy=(218, 73), xytext=(135, 185), ha='center', fontsize=7.5,
                arrowprops=dict(arrowstyle='->', color='#0F172A'))
    ax.annotate('新下隔板 139 g (受力側 14 mm, 4.50 kN)\n增重約 +54 g 列 V12，未計入 CG', xy=(392, 75), xytext=(520, 265), ha='center', fontsize=7.5,
                arrowprops=dict(arrowstyle='->', color='#0F172A'))
    ax.annotate('10mm前隔板\n(Z=989)', xy=(994, 75), xytext=(835, 195), ha='center', fontsize=7.5,
                arrowprops=dict(arrowstyle='->', color='#0F172A'))
    ax.annotate('不密封酬載艙 (Z=999–1,149)\n三獨立防水盒（擺位暫定）＋2×Ø4.0 mm 洩壓排水孔', xy=(1074, 77), xytext=(1290, 225),
                ha='center', fontsize=7.5, fontweight='bold', color='#B91C1C',
                arrowprops=dict(arrowstyle='->', color='#DC2626'))
    ax.annotate('2mm後隔板 (Z=1,149)', xy=(1150, -75), xytext=(1160, -205), ha='center', fontsize=7.5,
                arrowprops=dict(arrowstyle='->', color='#0F172A'))
    ax.annotate('環隙發泡 AB 膠 (5.00 L；全箭 18.10 L，約 1.19 kg EST，總量上限 1.30 kg)', xy=(2246, -66), xytext=(2246, -195), ha='center', fontsize=7.5,
                color='#3730A3', arrowprops=dict(arrowstyle='->', color='#4338CA'))
    ax.axvline(1854.5, color='#DC2626', ls='-.', lw=1.2)
    ax.text(1854.5, 235, '起飛 CG = 1,854.5 mm (V11)', color='#DC2626', fontsize=8, ha='center', fontweight='bold',
            bbox=dict(boxstyle='round,pad=0.2', fc='white', ec='#FCA5A5', alpha=0.92))
    ax.set_xlim(-100, 3000)
    ax.set_ylim(-365, 355)
    ax.set_xlabel('軸向座標 Z (mm)')
    ax.set_ylabel('徑向 R (mm)')
    ax.grid(True, ls=':', alpha=0.4)
    add_title_and_scale(ax, 'SYS.4', '全箭內部配置縱剖面圖（V11）',
                        '起飛 27.827 kg／乾重 12.527 kg （含配重 0.60 kg）| 雙飛控、新下隔板、傘艙 (Ø1.10 m 阻力傘+Ø2.32 m 主傘)、不密封酬載艙、發泡 AB 膠 18.10 L',
                        '比例 1:9 (實物等比)', 400, 50, -305)
    plt.tight_layout(rect=[0, 0.025, 1, 1])
    save(fig, '02_SYS4_內部配置圖.png')


# 3. STR.19、SYS.15 耦合段 + 第8項 78mm vs 77mm (True Scale ~1:2)
def make_03():
    fig, (ax1, ax2) = plt.subplots(2, 1, figsize=(12, 8.5), dpi=300)
    z_nc = np.linspace(0, 179, 40)
    r_nc = 77 * (z_nc / 179) ** 0.75
    ax1.fill_between(z_nc, -r_nc, r_nc, color='#E2E8F0', ec='#1E293B', lw=1.4)
    ax1.add_patch(patches.Rectangle((179, 70.25), 78, 4.5, fc='#94A3B8', ec='#1E293B', lw=1.0))
    ax1.add_patch(patches.Rectangle((179, -74.75), 78, 4.5, fc='#94A3B8', ec='#1E293B', lw=1.0))
    ax1.add_patch(patches.Rectangle((179, 75.0), 180, 2.0, fc='#BFDBFE', ec='#1D4ED8', lw=1.0))
    ax1.add_patch(patches.Rectangle((179, -77.0), 180, 2.0, fc='#BFDBFE', ec='#1D4ED8', lw=1.0))
    ax1.plot([218, 218], [67, 82], 'r-', lw=2.2)
    ax1.plot([218, 218], [-82, -67], 'r-', lw=2.2)
    ax1.text(205, 92, '8 顆 M3（每 45°）徑向鎖箭身外殼\n自印 PA6-GF 肩部厚 4.5 mm（內徑 140.5 mm）；孔壁 SF 乾 3.61／吸濕 2.17', ha='center', fontsize=8, color='#DC2626', fontweight='bold')
    draw_dim(ax1, 179, -77, 257, -77, '鼻錐插接段重疊 = 78.0 mm (規範 >= 0.5D = 77.0 mm，僅多 1.0 mm！)', offset=-28)
    ax1.axvline(179 + 77, ymin=0.27, ymax=0.83, color='#059669', ls='--', lw=1.1)
    ax1.text(179 + 77, 20, '0.5D=77mm', color='#059669', fontsize=7.5, ha='right', rotation=90)
    ax1.set_xlim(-110, 480)
    ax1.set_ylim(-185, 130)
    add_title_and_scale(ax1, 'STR.19 / SYS.15 (A)', '鼻錐可滑動介面重疊（Z = 179 ~ 257 mm）', '', '比例 1:1.6 (實物等比)', 50, -60, -168)
    ax1.grid(True, ls=':', alpha=0.4)

    ax2.add_patch(patches.Rectangle((430, 75), 182, 2, fc='#BFDBFE', ec='#1D4ED8', lw=1.0))
    ax2.add_patch(patches.Rectangle((430, -77), 182, 2, fc='#BFDBFE', ec='#1D4ED8', lw=1.0))
    ax2.add_patch(patches.Rectangle((612, 75), 182, 2, fc='#FDE68A', ec='#B45309', lw=1.0))
    ax2.add_patch(patches.Rectangle((612, -77), 182, 2, fc='#FDE68A', ec='#B45309', lw=1.0))
    ax2.add_patch(patches.Rectangle((533, 73), 158, 1.5, fc='#86EFAC', ec='#15803D', lw=1.0))
    ax2.add_patch(patches.Rectangle((533, -74.5), 158, 1.5, fc='#86EFAC', ec='#15803D', lw=1.0))
    draw_dim(ax2, 533, 77, 612, 77, '上重疊 79.0\n(>=77.5)', offset=20, color='#15803D')
    draw_dim(ax2, 612, 77, 691, 77, '下重疊 79.0\n(>=77.5)', offset=20, color='#15803D')
    draw_dim(ax2, 533, -77, 691, -77, '對稱耦合管總長 158.0 mm (雙側各 79.0 mm >= 0.5D=77 mm 合格)', offset=-28)
    ax2.set_xlim(325, 915)
    ax2.set_ylim(-185, 130)
    ax2.set_xlabel('軸向座標 Z (mm，以耦合段 #1 Z=612 mm 為例；#2 Z=912、#3 Z=1,912 mm 同構型)')
    add_title_and_scale(ax2, 'STR.19 / SYS.15 (B)', '艙段玻纖耦合管（OD 149 / ID 146 / t 1.5 mm）', '', '比例 1:1.6 (實物等比)', 50, 375, -168)
    ax2.grid(True, ls=':', alpha=0.4)
    plt.tight_layout(rect=[0, 0.025, 1, 1])
    save(fig, '03_STR19_SYS15_耦合段與可滑動介面.png')


# 4. STR.1 箭尾介面圖 (True Scale ~1:4)
def make_04():
    fig, ax = plt.subplots(figsize=(14, 5.5), dpi=300)
    ax.add_patch(patches.Rectangle((1912, 75), 960, 2, fc='#E2E8F0', ec='#1E293B', lw=1.2))
    ax.add_patch(patches.Rectangle((1912, -77), 960, 2, fc='#E2E8F0', ec='#1E293B', lw=1.2))
    ax.add_patch(patches.Rectangle((1918, -54.75), 954, 109.5, fc='#FECACA', ec='#991B1B', lw=1.2))
    ax.add_patch(patches.Rectangle((2852, -63.5), 20, 127, fc='#EF4444', ec='#7F1D1D', lw=1.2))
    ax.add_patch(patches.Polygon([[2872, -45], [2906, -55], [2906, 55], [2872, 45]], fc='#DC2626', ec='#7F1D1D', lw=1.1))
    ax.plot([2865, 2880], [58, 58], 'k-', lw=2.2)
    ax.plot([2865, 2880], [-58, -58], 'k-', lw=2.2)
    ax.annotate('8xM5 鎖固孔\n(Z=2,872 mm 底部介面)', xy=(2872, 58), xytext=(2930, 130), fontsize=8, arrowprops=dict(arrowstyle='->', color='k'))
    z_mcg = 2872 - 442
    ax.plot(z_mcg, 0, 'ko', ms=7)
    ax.plot(z_mcg, 0, 'w+', ms=5)
    draw_dim(ax, z_mcg, 0, 2872, 0, '馬達質心距底部鎖固面 442.0 mm (Z=2,430 mm)', offset=-115)
    for zr in [2690, 2772, 2854]:
        ax.add_patch(patches.Rectangle((zr, 65), 14, 10, fc='#64748B', ec='k', lw=0.7))
        ax.add_patch(patches.Rectangle((zr, -75), 14, 10, fc='#64748B', ec='k', lw=0.7))
    ax.add_patch(patches.Polygon([[2672, 77], [2762, 192], [2832, 192], [2872, 77]], fc='#334155', ec='k', alpha=0.85))
    ax.add_patch(patches.Rectangle((2672, 65), 200, 12, fc='#475569', ec='k', lw=0.9))
    ax.annotate('三固鎖環 M5 + 12 mm 翼根嵌入段\n(Z=2,672~2,872 mm)', xy=(2772, 71), xytext=(2480, 155), fontsize=8, arrowprops=dict(arrowstyle='->', color='#0F172A'))
    ax.set_xlim(1880, 3060)
    ax.set_ylim(-210, 240)
    ax.set_xlabel('軸向座標 Z (mm)')
    ax.set_ylabel('徑向 R (mm)')
    ax.grid(True, ls=':', alpha=0.4)
    add_title_and_scale(ax, 'STR.1', '箭尾與公版推進系統介面圖（依附件 16 STEP）',
                        'Pioneer-10K 包圍盒 988x127 mm | 8xM5 鎖固 | 質心距底部 442 mm | 26 層 T300 尾翼+三固鎖環',
                        '比例 1:4 (實物等比)', 200, 1920, -180)
    plt.tight_layout(rect=[0, 0.025, 1, 1])
    save(fig, '04_STR1_箭尾介面圖.png')


# 5. STR.4 定心環位置 (True Scale ~1:4)
def make_05():
    fig, ax = plt.subplots(figsize=(14, 5.2), dpi=300)
    ax.add_patch(patches.Rectangle((1912, 75), 960, 2, fc='#E2E8F0', ec='#1E293B', lw=1.2))
    ax.add_patch(patches.Rectangle((1912, -77), 960, 2, fc='#E2E8F0', ec='#1E293B', lw=1.2))
    ax.add_patch(patches.Rectangle((1918, -54.75), 954, 109.5, fc='#FECACA', ec='#991B1B', lw=1.2))
    ax.axvline(2430, color='#DC2626', ls='--', lw=1.4)
    ax.text(2445, 125, '發動機質心 Z = 2,430 mm\n(規範要求至少 2 組定心環於此前方)', color='#DC2626', ha='left', fontsize=8.5, fontweight='bold')
    for zc, name in [(1995, '前定心環 #1\nZ=1,995 mm'), (2320, '中定心環 #2\nZ=2,320 mm')]:
        ax.add_patch(patches.Rectangle((zc, 55.25), 12, 19.75, fc='#2563EB', ec='#1E3A8A', lw=1.1))
        ax.add_patch(patches.Rectangle((zc, -75.0), 12, 19.75, fc='#2563EB', ec='#1E3A8A', lw=1.1))
        ax.annotate(name, xy=(zc + 6, 75), xytext=(zc + 6, 125), ha='center', fontsize=8, color='#1E3A8A', arrowprops=dict(arrowstyle='->', color='#1E3A8A'))
    ax.text(2400, -145, '±2σ 熱膨脹間隙檢核：馬達峰值 +127.6 °C (ΔT=100 K) 膨脹 ΔD 約 0.29 mm -> 內孔預留 >= 0.5 mm 直徑間隙',
            ha='center', fontsize=8, bbox=dict(boxstyle='round', fc='#FEF3C7', ec='#D97706'))
    ax.set_xlim(1890, 2910)
    ax.set_ylim(-195, 195)
    ax.set_xlabel('軸向座標 Z (mm)')
    ax.set_ylabel('徑向 R (mm)')
    ax.grid(True, ls=':', alpha=0.4)
    add_title_and_scale(ax, 'STR.4', '發動機段定心環位置與熱膨脹間隙圖',
                        '6061-T6 定心環 x2 組位於質心前方 (Z < 2,430 mm)，並用機械鎖固避免 DP490 高溫軟化',
                        '比例 1:4 (實物等比)', 200, 1910, -170)
    plt.tight_layout(rect=[0, 0.025, 1, 1])
    save(fig, '05_STR4_定心環位置.png')


# 6. STR.7 滑塊與航電開關位置 (True Scale ~1:9)
def make_06():
    fig, ax = plt.subplots(figsize=(16, 4.8), dpi=300)
    ax.add_patch(patches.Rectangle((179, -77), 2693, 154, fc='#F8FAFC', ec='#1E293B', lw=1.3))
    z_nc = np.linspace(0, 179, 40)
    r_nc = 77 * (z_nc / 179) ** 0.75
    ax.fill_between(z_nc, -r_nc, r_nc, color='#E2E8F0', ec='#1E293B', lw=1.3)
    for zb, lbl in [(1680, '上滑塊 Z=1,680 mm\n(距尾 1,192 mm <= 120 cm)'), (2842, '下滑塊 Z=2,842 mm\n(距尾 30 mm)')]:
        ax.add_patch(patches.Rectangle((zb - 8, 77), 16, 15, fc='#0F172A', ec='k'))
        ax.annotate(lbl, xy=(zb, 92), xytext=(zb - 120 if zb > 2000 else zb, 195), ha='center', fontsize=8, fontweight='bold',
                    arrowprops=dict(arrowstyle='->', color='#0F172A'))
    ax.axvline(1854.5, color='#DC2626', ls='-.', lw=1.4)
    ax.text(1854.5, -195, '起飛 CG = 1,854.5 mm (V11，上限 1,875 mm，分居上下滑塊之間，合格)', color='#DC2626', ha='center', fontsize=8, fontweight='bold',
            bbox=dict(boxstyle='round,pad=0.2', fc='white', ec='#FCA5A5'))
    ax.add_patch(patches.Rectangle((290, -77), 45, 16, fc='#2563EB', ec='k'))
    ax.annotate('航電 Safe/Arm 實體開關 & RBF (Z=290~350，開孔位置暫定)', xy=(312, -77), xytext=(460, -210), ha='center', fontsize=8, color='#1D4ED8',
                arrowprops=dict(arrowstyle='->', color='#1D4ED8'))
    ax.add_patch(patches.Rectangle((1040, -77), 30, 14, fc='#16A34A', ec='k'))
    ax.annotate('酬載實體開關 C&K 7101K2ZBE (開孔+防水帽，位置暫定) & XT30', xy=(1055, -77), xytext=(1100, -260), ha='center', fontsize=8, color='#15803D',
                arrowprops=dict(arrowstyle='->', color='#15803D'))
    ax.set_xlim(-60, 2980)
    ax.set_ylim(-350, 340)
    ax.set_xlabel('軸向座標 Z (mm)')
    ax.set_ylabel('徑向 R (mm)')
    ax.grid(True, ls=':', alpha=0.4)
    add_title_and_scale(ax, 'STR.7', '軌道滑塊與航電／酬載開關位置配置圖',
                        '滑塊採公版+M6鞍型墊圈與金屬背板 (0°方位) | 開關位於 180°/90° 側完全避讓發射架導軌',
                        '比例 1:9 (實物等比)', 400, 50, -300)
    plt.tight_layout(rect=[0, 0.025, 1, 1])
    save(fig, '06_STR7_滑塊與航電開關位置.png')


# 7. PAY.8 不密封酬載艙、三防水盒配置與 2xØ4.0 mm 洩壓孔 (True Scale ~1:1.6, 雙視圖)
def make_07():
    fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(16.5, 7.2), dpi=300, gridspec_kw={'width_ratios': [1.22, 1.0]})

    # --- Left Panel: Z-Y Longitudinal Section (True Scale) ---
    ax1.add_patch(patches.Rectangle((965, 75), 225, 2, fc='#CBD5E1', ec='#1E293B', lw=1.1))
    ax1.add_patch(patches.Rectangle((965, -77), 225, 2, fc='#CBD5E1', ec='#1E293B', lw=1.1))
    ax1.add_patch(patches.Rectangle((999, -75), 150, 150, fc='#F8FAFC', ec='none'))
    # Front bulkhead (10 mm, Z=989..999) and Rear bulkhead (2 mm, Z=1149..1151)
    ax1.add_patch(patches.Rectangle((989, -75), 10, 150, fc='#64748B', ec='#0F172A', lw=1.0))
    ax1.add_patch(patches.Rectangle((1149, -75), 2, 150, fc='#475569', ec='#0F172A', lw=1.0))
    # 3D-printed mounting rails / brackets (schematic)
    ax1.plot([999, 1149], [20, 20], color='#94A3B8', lw=1.2, ls=':')
    ax1.plot([999, 1149], [-15.5, -15.5], color='#94A3B8', lw=1.2, ls=':')
    # Box 1: GPS waterproof box (130 x 70 x 38 mm, Z=1009..1139, Y=+22..+60)
    ax1.add_patch(patches.Rectangle((1009, 22), 130, 38, fc='#FED7AA', ec='#9A3412', lw=1.2))
    ax1.text(1074, 41, '公版 GPS 防水盒\n130×70×38 mm (+Y 朝天)', ha='center', va='center',
             fontsize=7.8, fontweight='bold', color='#7C2D12')
    # Box 2: POF PCB waterproof box (125 x 80 x 30 mm, Z=1034..1114, Y=-15..+15)
    ax1.add_patch(patches.Rectangle((1034, -15), 80, 30, fc='#BBF7D0', ec='#166534', lw=1.2))
    ax1.text(1074, 0, 'POF 板防水盒\n125×80×30 (板113×67)', ha='center', va='center',
             fontsize=7.4, fontweight='bold', color='#14532D')
    # Box 3: Battery waterproof box (90 x 50 x 30 mm, Z=1029..1119, Y=-46..-16)
    ax1.add_patch(patches.Rectangle((1029, -46), 90, 30, fc='#DDD6FE', ec='#5B21B6', lw=1.2))
    ax1.text(1074, -31, '電池組防水盒\n90×50×30 mm (-Y 置底)', ha='center', va='center',
             fontsize=7.5, fontweight='bold', color='#4C1D95')
    # POF optical fibers exiting rear of POF box with 3M DP490 potting through rear bulkhead
    ax1.plot([1114, 1190], [5, 5], color='#15803D', lw=1.8)
    ax1.plot([1114, 1190], [-5, -5], color='#0284C7', lw=1.8, ls='--')
    ax1.add_patch(patches.Rectangle((1113, -7), 6, 14, fc='#F59E0B', ec='#92400E', lw=0.8))
    # XT30 key line from GPS box front
    ax1.plot([1009, 989, 976], [52, 52, 76], color='#EA580C', lw=1.5)
    # 2xØ4.0 mm vent/drain holes at Z=1,074 mm on shell
    ax1.add_patch(patches.Rectangle((1072, 74.5), 4, 3.0, fc='#DC2626', ec='#7F1D1D', lw=0.8, zorder=6))
    ax1.add_patch(patches.Rectangle((1072, -77.5), 4, 3.0, fc='#DC2626', ec='#7F1D1D', lw=0.8, zorder=6))
    # Annotations (strictly separated, zero overlap)
    ax1.annotate('XT30 鑰匙線\n(M8 格蘭頭+防水帽)', xy=(977, 74), xytext=(945, 108),
                 ha='left', fontsize=7.3, color='#C2410C',
                 arrowprops=dict(arrowstyle='->', color='#EA580C'))
    ax1.annotate('無側壁維修口 (PAY.8)\n由 Z=912 mm 耦合分離拆裝', xy=(994, 75), xytext=(1038, 120),
                 ha='center', fontsize=7.6, fontweight='bold', color='#1E293B',
                 arrowprops=dict(arrowstyle='->', color='#1E293B'))
    ax1.annotate('2×Ø4.0 mm 洩壓兼進排水孔 (Z=1,074)\n180° 對向；上升 ΔP=8.7 Pa / 傘降 <0.1 Pa',
                 xy=(1074, 77), xytext=(1148, 112), ha='center', fontsize=7.6, fontweight='bold', color='#B91C1C',
                 arrowprops=dict(arrowstyle='->', color='#DC2626'))
    ax1.annotate('POF 光纖出線\n3M DP490 灌膠密封', xy=(1119, 0), xytext=(1192, -44),
                 ha='center', fontsize=7.3, color='#15803D',
                 bbox=dict(boxstyle='round,pad=0.18', fc='white', ec='#86EFAC', alpha=0.9),
                 arrowprops=dict(arrowstyle='->', color='#15803D'))
    draw_dim(ax1, 999, -77, 1149, -77, '不密封酬載艙淨內長 150.0 mm (Z = 999–1,149)', offset=-22, fontsize=7.8)
    ax1.set_xlim(938, 1230)
    ax1.set_ylim(-152, 148)
    ax1.set_xlabel('軸向座標 Z (mm)')
    ax1.set_ylabel('徑向 Y (mm，+Y 漂浮朝天側)')
    ax1.grid(True, ls=':', alpha=0.4)
    add_title_and_scale(ax1, 'PAY.8 (A)', '不密封酬載艙縱剖面與洩壓孔配置',
                        '三獨立剛性防水盒＋2×Ø4.0 mm 洩壓排水孔（無側壁維修口）',
                        '比例 1:1.6 (實物等比)', 40, 962, -138)

    # --- Right Panel: X-Y Cross Section at Z=1,074 mm (True Scale) ---
    outer_c = patches.Circle((0, 0), 77.0, fc='#CBD5E1', ec='#1E293B', lw=1.2)
    inner_c = patches.Circle((0, 0), 75.0, fc='#F8FAFC', ec='#475569', lw=0.9)
    ax2.add_patch(outer_c)
    ax2.add_patch(inner_c)
    ax2.axhline(0, color='#94A3B8', lw=0.6, ls=':')
    ax2.axvline(0, color='#94A3B8', lw=0.6, ls=':')
    # Exact cross-section boxes from 結構組_浮力結構容積與質量計算_20261126.md §4.1
    ax2.add_patch(patches.Rectangle((-35, 22), 70, 38, fc='#FED7AA', ec='#9A3412', lw=1.2))
    ax2.text(0, 41, 'GPS 盒\n70×38 (r=69.5)', ha='center', va='center', fontsize=7.6, fontweight='bold', color='#7C2D12')
    ax2.add_patch(patches.Rectangle((-72, -15), 125, 30, fc='#BBF7D0', ec='#166534', lw=1.2))
    ax2.text(-5, 0, 'POF 板防水盒\n125×30 (偏-X, r=73.5)', ha='center', va='center', fontsize=7.5, fontweight='bold', color='#14532D')
    ax2.add_patch(patches.Rectangle((-25, -46), 50, 30, fc='#DDD6FE', ec='#5B21B6', lw=1.2))
    ax2.text(0, -31, '電池組盒\n50×30 (r=52.4)', ha='center', va='center', fontsize=7.5, fontweight='bold', color='#4C1D95')
    # Physical toggle switch C&K 7101K2ZBE through shell wall (-X side) with IP67 boot
    ax2.add_patch(patches.Rectangle((-84, -4), 10, 8, fc='#2563EB', ec='#1E3A8A', lw=1.0, zorder=7))
    ax2.plot([-74, -67], [0, 0], color='#2563EB', lw=1.8, zorder=6)
    ax2.annotate('酬載實體開關\nC&K 7101K2ZBE\n(穿殼 Ø6.35+IP67帽)', xy=(-80, 0), xytext=(-124, 54),
                 ha='left', fontsize=7.3, fontweight='bold', color='#1D4ED8',
                 arrowprops=dict(arrowstyle='->', color='#2563EB'))
    # 2xØ4.0 mm vent/drain holes at +45 deg and -135 deg (180 deg opposite, avoiding -X switch & 0 deg rail)
    for ang_deg in [45, -135]:
        rad = np.deg2rad(ang_deg)
        xh, yh = 76.0 * np.cos(rad), 76.0 * np.sin(rad)
        ax2.plot(xh, yh, 'o', color='#DC2626', ms=6.0, mec='#7F1D1D', zorder=7)
    ax2.annotate('2×Ø4.0 mm 洩壓排水孔\n(180°對向，避開開關孔與滑塊)', xy=(76 * np.cos(np.pi / 4), 76 * np.sin(np.pi / 4)),
                 xytext=(72, 108), ha='center', fontsize=7.4, fontweight='bold', color='#B91C1C',
                 arrowprops=dict(arrowstyle='->', color='#DC2626'))
    ax2.annotate('', xy=(76 * np.cos(-3 * np.pi / 4), 76 * np.sin(-3 * np.pi / 4)),
                 xytext=(-74, -88), arrowprops=dict(arrowstyle='->', color='#DC2626'))
    ax2.text(-74, -93, '對向 Ø4.0 mm 孔', ha='center', va='top', fontsize=7.3, color='#B91C1C', fontweight='bold')
    ax2.text(-20, 86, '+Y 漂浮朝天側 (GPS 出水高度 V11 未重算)', ha='center', fontsize=7.4, fontweight='bold', color='#9A3412')
    ax2.text(10, -108, '-Y 重心置底 (自扶正力矩 V11 未重算)', ha='center', fontsize=7.4, color='#5B21B6')
    ax2.set_xlim(-126, 128)
    ax2.set_ylim(-152, 148)
    ax2.set_xlabel('橫向 X (mm，OD 154 / ID 150 mm)')
    ax2.set_ylabel('橫向 Y (mm)')
    ax2.grid(True, ls=':', alpha=0.4)
    add_title_and_scale(ax2, 'PAY.8 (B)', '橫截面三防水盒與穿殼開關配置',
                        '三層互不干涉 (餘裕 >= 1.5 mm，暫定)；C&K 7101K2ZBE 穿殼開孔取代磁簧',
                        '比例 1:1.6 (等比)', 40, -106, -138)

    fig.text(0.5, 0.015,
             '防水盒尺寸與擺位暫定，結構組 1/7 定案：POF 盒 125×80×30 mm 經查裝不下板子與接頭，另有轉 90° 的初稿待確認。\n取消 O-ring、ePTFE 透氣閥與磁簧 SW200；三獨立防水盒壁厚 >= 2.5 mm 免開透氣孔；酬載電源改穿殼 C&K 7101K2ZBE＋IP67 帽。',
             ha='center', va='bottom', fontsize=8.5, color='#334155',
             bbox=dict(boxstyle='round,pad=0.35', fc='#FEF3C7', ec='#D97706'))
    plt.tight_layout(rect=[0, 0.06, 1, 1])
    save(fig, '07_PAY8_艙段開口與密封配置.png')


# 8. PAY.5 應力釋放 (True Scale ~1:6)
def make_08():
    fig, ax = plt.subplots(figsize=(15, 5.2), dpi=300)
    ax.add_patch(patches.Rectangle((1100, -77), 1780, 154, fc='#F8FAFC', ec='#1E293B', lw=1.2))
    ax.add_patch(patches.Rectangle((1149, -75), 2, 150, fc='#64748B', ec='k'))
    ax.add_patch(patches.Rectangle((1145, 42), 18, 6, fc='#F59E0B', ec='#92400E'))
    ax.add_patch(patches.Rectangle((1145, -48), 18, 6, fc='#F59E0B', ec='#92400E'))
    ax.plot([1120, 2672, 2780], [45, 45, 150], 'g-', lw=2.0, label='量測光纖 (上尾翼)')
    ax.plot([1120, 2672], [-45, -45], 'b--', lw=2.0, label='參考光纖 (留於翼根殼體)')
    ax.add_patch(patches.Polygon([[2672, 77], [2762, 192], [2832, 192], [2872, 77]], fc='#CBD5E1', ec='k', alpha=0.6))
    ax.add_patch(patches.Rectangle((1918, -54.75), 954, 109.5, fc='#FECACA', ec='#991B1B', lw=0.8, alpha=0.35))
    ax.annotate('Ø3.5 mm 灌膠階梯密封套管\n(DOWSIL 732 / DP490 應力釋放，R_bend = ∞)', xy=(1154, 48), xytext=(1350, 145),
                fontsize=8, color='#92400E', fontweight='bold', arrowprops=dict(arrowstyle='->', color='#92400E'))
    ax.annotate('每隔 300 mm 設矽膠夾/RTV 點膠應力釋放\n避開馬達外殼高溫區 (PMMA Tg 約 100 °C)', xy=(1900, 45), xytext=(2000, 145),
                fontsize=8, arrowprops=dict(arrowstyle='->', color='#15803D'))
    ax.annotate('Z=2,672 mm 尾翼處分流：\n量測纖沿翼展佈設、參考纖留殼體', xy=(2672, 45), xytext=(2400, -165),
                fontsize=8, arrowprops=dict(arrowstyle='->', color='k'))
    ax.legend(loc='lower left', fontsize=8)
    ax.set_xlim(1080, 2930)
    ax.set_ylim(-250, 250)
    ax.set_xlabel('軸向座標 Z (mm)')
    ax.set_ylabel('徑向 R (mm)')
    ax.grid(True, ls=':', alpha=0.4)
    add_title_and_scale(ax, 'PAY.5', 'POF 塑膠光纖出纖與沿箭體應力釋放圖（走線示意）',
                        '軸向直穿出纖 + 灌膠套管 + 沿途固定夾 | 發動機段 (半徑 54.75 mm) 光纖須走環隙，實際半徑待酬載組與結構組定',
                        '比例 1:6 (實物等比)', 200, 1500, -215)
    plt.tight_layout(rect=[0, 0.025, 1, 1])
    save(fig, '08_PAY5_光纖走線與應力釋放.png')


# 塗裝：只畫已定的部分（隊長 2026-12-27）。RAPTOR 之後的底色、分界線與箭尾花樣未定，留白
PINK, NAVY, WHITE, INK = '#F5A1A0', '#14203D', '#F6F4F2', '#14203D'
EMBLEM = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..', 'assets', 'render', '隊徽_圓形彩色_黑底.jpg')
BAHN = r'C:\Windows\Fonts\bahnschrift.ttf'


def draw_livery(ax, z0=0.0, z1=2872.0):
    rgb = lambda c: np.array([int(c[k:k + 2], 16) for k in (1, 3, 5)]) / 255
    r = 77.0
    zz, yy = np.meshgrid(np.arange(z0, z1, 0.8), np.arange(-r, r, 0.4))
    img = np.empty(zz.shape + (4,))
    img[...] = np.append(rgb(PINK), 1.0)
    img[zz > 1280, :3] = rgb('#FFFFFF')  # 未定，留白
    img[zz < 110, :3] = rgb(NAVY)
    img[np.abs(yy) > np.where(zz < 179, 77 * (np.clip(zz, 0, 179) / 179) ** 0.75, 77), 3] = 0
    ax.imshow(img, extent=(z0, z1, -r, r), origin='lower', interpolation='nearest', zorder=2)
    ax.set_autoscale_on(False)
    if z0 == 0:
        z = np.linspace(0, 179, 60)
        rr = 77 * (z / 179) ** 0.75
        ax.plot(z, rr, z, -rr, color='#1E293B', lw=1.0, zorder=4)
    b = max(z0, 179)
    ax.plot([b, z1], [r, r], [b, z1], [-r, -r], color='#1E293B', lw=1.0, zorder=4)
    for seam in (179, 612, 912, 1912):
        if seam > z0:
            ax.plot([seam, seam], [-r, r], color='#1E293B', lw=0.7, zorder=4)
    for sg in (1, -1):
        ax.add_patch(patches.Polygon([[2672, sg * 77], [2762, sg * 192], [2832, sg * 192], [2872, sg * 77]], fc='#3A3F48', ec='#0F172A', lw=1.0, zorder=3))
    ax.add_patch(patches.Rectangle((2672, -1.6), 200, 3.2, fc='#6B7280', ec='#0F172A', lw=0.5, zorder=5))


def side_letter(ax, ch, z, height, color):
    """字母貼在圓柱面後的側視投影：橫向弧長 s 投影成 77·sin(s/77)。"""
    prop = FontProperties(family='DejaVu Sans', weight='bold')
    o = TextPath((0, 0), 'O', size=100, prop=prop).get_extents()
    tp = TextPath((0, 0), ch, size=100, prop=prop)
    b = tp.get_extents()
    path = Affine2D().translate(-(b.x0 + b.x1) / 2, -b.y0).scale(78 / o.width, height / b.height).transform_path(tp)
    path = path.interpolated(12) if not np.isin(path.codes, (3, 4)).any() else path
    v = path.vertices.copy()
    out = np.column_stack([z + height / 2 - v[:, 1], 77 * np.sin(v[:, 0] / 77)])
    ax.add_patch(patches.PathPatch(type(path)(out, path.codes), fc=color, ec='none', zorder=7))


def draw_marks(ax, label_z=1600):
    # 隊徽、ROCAFA、RAPTOR 都在最前面（隊長 2026-12-27）；後段留給贊助商
    ax.add_patch(patches.Ellipse((253.5, 0), 135, 118, fc='#0B0B0B', ec='none', zorder=5))
    if os.path.exists(EMBLEM):
        im = plt.imread(EMBLEM)
        ys, xs = np.nonzero(im.max(axis=2) > 60)  # 裁到剛好包住圖案的正方形
        cy, cx = (ys.min() + ys.max()) // 2, (xs.min() + xs.max()) // 2
        n = min(int(np.hypot(ys - cy, xs - cx).max() * 1.05), cy, cx, im.shape[0] - cy, im.shape[1] - cx)
        pic = ax.imshow(np.rot90(im[cy - n:cy + n, cx - n:cx + n]), extent=(186, 321, -59, 59), zorder=6,
                        interpolation='antialiased')  # 圖頂朝鼻錐
        pic.set_clip_path(patches.Ellipse((253.5, 0), 135, 118, transform=ax.transData))
    else:
        ax.text(253.5, 0, '隊徽', color='white', ha='center', va='center', fontsize=8, zorder=6)
    # 逐字直排，字頂朝鼻錐；字寬約 78 mm（圓周 ±29°），單側看得到完整字母。接縫 Z=612、912 落在字母間隔
    for word, z0, c in (('ROCAFA', 333, WHITE), ('RAPTOR', 846, INK)):
        for k, ch in enumerate(word):
            side_letter(ax, ch, z0 + 31 + k * 71, 62, c)
    for k, d in enumerate('311'):
        real_text(ax, d, 2521 + k * 58, 0, 50, rot=90, color=INK)
    for a, b in ((1295, 2480),):
        ax.add_patch(patches.Rectangle((a, -58), b - a, 116, fc='none', ec='#475569', lw=1.1, ls='--', zorder=7))
        ax.text(label_z, 0, f'贊助商 Logo 區（整段可用，長 {b - a} mm）\n底色、分界線與花樣未定', ha='center', va='center', fontsize=9, fontweight='bold',
                color='#475569', zorder=7, clip_on=True)


# 9. SYS.23 識別標記（位置照渲染圖；311 依規範 6.4.3 附圖直排在每片尾翼前方的箭身上）
def make_09():
    fig, (ax1, ax2) = plt.subplots(2, 1, figsize=(16, 9.6), dpi=300, gridspec_kw={'height_ratios': [1.0, 1.35]})
    ax1.set_xlim(-60, 2990)
    ax1.set_ylim(-330, 290)
    draw_livery(ax1)
    draw_marks(ax1)
    ax1.set_aspect('equal')
    draw_dim(ax1, 186, -70, 321, -70, '隊徽 Ø135', offset=-50)
    ax1.axvline(612, color='#DC2626', ls='--', lw=1.1, zorder=8)
    ax1.text(620, 235, '分離面 Z=612（落在字母之間）', color='#DC2626', fontsize=8, fontweight='bold')
    draw_dim(ax1, 333, -40, 750, -40, 'ROCAFA 直排\n每字 62 高 × 78 寬、全長 417', offset=-80)
    draw_dim(ax1, 846, -40, 1263, -40, 'RAPTOR 直排\n每字 62 高 × 78 寬、全長 417', offset=-80)
    draw_dim(ax1, 750, 40, 846, 40, '間隔 96', offset=65)
    ax1.annotate('隊伍編號 311（緊貼尾翼前方，4 片各一組）', xy=(2579, 77), xytext=(2300, 215), ha='center', fontsize=8.5,
                 fontweight='bold', color='#B91C1C', arrowprops=dict(arrowstyle='->', color='#B91C1C'))
    ax1.set_ylabel('徑向 R (mm)')
    ax1.grid(True, ls=':', alpha=0.4)
    add_title_and_scale(ax1, 'SYS.23 (A)', '全箭識別標記配置',
                        '由前往後：隊徽、ROCAFA、RAPTOR、贊助商 Logo | 尾翼前方箭身：311', '比例 1:9 (實物等比)', 400, 50, -285)

    # (B) 正對一片尾翼看，鼻錐在左，豎立時由上往下讀 3、1、1
    ax2.set_xlim(1860, 3040)
    ax2.set_ylim(-230, 225)
    draw_livery(ax2, 1862.0)
    draw_marks(ax2, 2195)
    ax2.set_xlim(1860, 3040)
    ax2.set_ylim(-230, 225)
    ax2.set_aspect('equal')
    draw_dim(ax2, 2496, -20, 2546, -20, '每字高 50 mm', offset=-85, fontsize=8)
    draw_dim(ax2, 2496, 20, 2662, 20, '三字含 8 mm 間隔 166 mm', offset=80, fontsize=8)
    draw_dim(ax2, 2662, -20, 2672, -20, '10', offset=-85, fontsize=8)
    ax2.annotate('', xy=(1880, 112), xytext=(1980, 112), arrowprops=dict(arrowstyle='->', color='#1D4ED8', lw=1.6))
    ax2.text(1990, 112, '鼻錐（豎立時朝上）', va='center', fontsize=8.5, color='#1D4ED8', fontweight='bold')
    ax2.text(1885, 175, '規範 6.4.3 與附圖：每片尾翼前方的箭身標 311，由前到後直排，字頂朝鼻錐，每 90° 一組；字高 >= 50 mm、筆劃 >= 8 mm。',
             fontsize=8.5, color='#B91C1C', fontweight='bold', va='center')
    ax2.set_xlabel('軸向座標 Z (mm)')
    ax2.set_ylabel('橫向 (mm)')
    ax2.grid(True, ls=':', alpha=0.4)
    add_title_and_scale(ax2, 'SYS.23 (B)', '發動機段標記（正對一片尾翼看）', '', '比例 1:3 (實物等比)', 100, 1910, -200)
    plt.tight_layout(rect=[0, 0.025, 1, 1])
    save(fig, '09_SYS23_識別標記.png')


# 10. STR.10 塗裝規劃（照渲染圖）
def make_10():
    fig, ax = plt.subplots(figsize=(16, 4.8), dpi=300)
    ax.set_xlim(-80, 2990)
    ax.set_ylim(-350, 340)
    draw_livery(ax)
    draw_marks(ax)
    ax.set_aspect('equal')
    for z, x, t in [(55, 90, '鼻錐尖：深藍（照渲染圖）'), (1000, 1000, '前段：ROCAFA 粉（#F5A1A0）'), (1880, 1880, 'RAPTOR 之後：塗裝未定')]:
        ax.annotate(t, xy=(z, 60 if z < 100 else 77), xytext=(x, 190), ha='center', fontsize=8.5, fontweight='bold', color='#1E293B',
                    arrowprops=dict(arrowstyle='->', color='#1E293B'))
    ax.text(2797, 215, '尾翼：碳纖原色', ha='center', fontsize=8.5, color='#1E293B', fontweight='bold')
    ax.text(1650, -250, '後段塗裝定案時：不可把 311 擠離尾翼前方，311 底色要有明顯對比（6.4.3）；主色用淺色調（6.4.4）；強烈不建議藍、綠、棕（6.4.5）。',
            ha='center', fontsize=8.5, bbox=dict(boxstyle='round', fc='#FEF3C7', ec='#D97706'))
    ax.set_xlabel('軸向座標 Z (mm)')
    ax.set_ylabel('徑向 R (mm)')
    ax.grid(True, ls=':', alpha=0.4)
    add_title_and_scale(ax, 'STR.10', '全箭塗裝規劃圖', '只畫已定的部分，後段留白；標記位置見圖 09', '比例 1:9 (實物等比)', 400, 50, -300)
    plt.tight_layout(rect=[0, 0.025, 1, 1])
    save(fig, '10_STR10_塗裝規劃.png')


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description='Generate true-scale PDR structural engineering drawings.')
    parser.add_argument('--out-dir', default=DEFAULT_CLOUD_DIR, help='Output directory for PNGs (defaults to cloud folder, not repo)')
    parser.add_argument('--only', nargs='+', help='Optional drawing numbers to generate (e.g. --only 02 07)')
    args = parser.parse_args()
    OUT_DIR = os.path.abspath(args.out_dir)
    os.makedirs(OUT_DIR, exist_ok=True)
    all_fns = {
        '01': make_01, '02': make_02, '03': make_03, '04': make_04, '05': make_05,
        '06': make_06, '07': make_07, '08': make_08, '09': make_09, '10': make_10,
    }
    targets = args.only if args.only else list(all_fns.keys())
    for key in targets:
        k = key.zfill(2)
        if k not in all_fns:
            raise ValueError(f'Unknown drawing id: {key}')
        all_fns[k]()
    print(f'Generated drawings {targets} in {OUT_DIR}')
