"""撰寫：◆CC 2027-01-01，01-02 改成新尾翼（翼展 125、後掠 97.8、埋入 12、26 層）。手機錄音找尾翼頻率。用法：python 敲擊頻率分析.py 錄音.wav [膠]；python 敲擊頻率分析.py 自我測試
每一下敲擊各擬合一條會衰減的弦波，比看頻譜圖準（頻譜一格約 3 Hz，看不出 1% 的差別）。"""
import sys, wave
import numpy as np
from scipy.optimize import least_squares
from scipy.signal import butter, sosfiltfilt
EXP = {'M5': {'26 層': (161.9, 606.9)}, '膠': {'26 層': (203.4, 684.6)}}   # 分析值 Hz，../尾翼測試座_20270101/預估頻率.py


def load(p):
    with wave.open(p) as w:
        n, ch, sw, fs = w.getnframes(), w.getnchannels(), w.getsampwidth(), w.getframerate(); b = w.readframes(n)
    if sw == 3: a = np.frombuffer(b, np.uint8).reshape(-1, 3); x = (a[:, 0].astype(np.int32) << 8 | a[:, 1].astype(np.int32) << 16 | a[:, 2].astype(np.int32) << 24) / 2 ** 31
    else: x = np.frombuffer(b, {2: np.int16, 4: np.int32}[sw]) / 2. ** (8 * sw - 1)
    return fs, x.reshape(-1, ch).mean(1)


def hits(x, fs):                                     # 找每一下：能量突然跳高，兩下至少隔 0.8 秒
    h = max(1, int(.002 * fs)); e = np.sqrt(np.convolve(sosfiltfilt(butter(4, 100, 'high', fs=fs, output='sos'), x) ** 2, np.ones(h) / h, 'same')); th = max(8 * np.median(e), .15 * np.percentile(e, 99.9)); out = []
    for i in np.flatnonzero(e > th):
        if not out or i - out[-1] > .8 * fs: out.append(i)
    return out


def fit(x, fs, i, lo, hi):
    y = sosfiltfilt(butter(4, (lo, hi), 'band', fs=fs, output='sos'), x[max(0, i - int(.2 * fs)): i + int(.6 * fs)]); k = min(i, int(.2 * fs)) + int(.012 * fs); y = y[k:k + int(.35 * fs)]
    if len(y) < .1 * fs: return None
    y = y / (np.abs(y).max() + 1e-12); t = np.arange(len(y)) / fs; Y = np.abs(np.fft.rfft(y * np.hanning(len(y)), 1 << 18)); f = np.fft.rfftfreq(1 << 18, 1 / fs); b = (f > lo) & (f < hi); f0 = f[b][Y[b].argmax()]

    def mod(p): M = np.exp(-p[1] * t)[:, None] * np.c_[np.cos(2 * np.pi * p[0] * t), np.sin(2 * np.pi * p[0] * t)]; c = np.linalg.lstsq(M, y, rcond=None)[0]; return M @ c
    r = least_squares(lambda p: mod(p) - y, (f0, 20.), x_scale=(.5, 5), bounds=((lo, .1), (hi, 600))); q = 1 - (r.fun ** 2).sum() / (y ** 2).sum()
    return r.x[0], r.x[1] / (2 * np.pi * r.x[0]) * 100, q


def analyse(x, fs, cond):
    H = hits(x, fs); print(f'找到 {len(H)} 下敲擊'); out = []
    for m, nm in enumerate(('第一階（彎曲）', '第二階（扭轉）')):
        c = [v[m] for v in EXP[cond].values()]; lo, hi = min(c) * .85, max(c) * 1.15; R = [r for r in (fit(x, fs, i, lo, hi) for i in H) if r and r[2] > .8]
        if len(R) < 3: print(f'{nm}：只有 {len(R)} 下看得清楚（{lo:.0f} 到 {hi:.0f} Hz），重錄'); out.append(None); continue
        f = np.array([r[0] for r in R]); f = f[np.abs(f - np.median(f)) < .02 * np.median(f)]; s = f.std(ddof=1); d = '、'.join(f'{k} {v[m]:.0f} Hz 差 {(f.mean() / v[m] - 1) * 100:+.1f}%{" 合格" if abs(f.mean() / v[m] - 1) < .1 else " 不合格"}' for k, v in EXP[cond].items())
        print(f'{nm}：{f.mean():.2f} Hz，{len(f)} 下的散布 {s / f.mean() * 100:.2f}%，阻尼 {np.median([r[1] for r in R]):.2f}%；{d}'); out.append(f.mean())
    return out


def selftest():
    rng = np.random.default_rng(1); fs = 48000; bad = 0
    for cond, (f1, f2, f3) in (('M5', (158.3, 588.2, 870)), ('膠', (207.1, 701.4, 1016))):
        for z in (.004, .015):
            x = rng.normal(0, .004, 12 * fs) + .01 * np.sin(2 * np.pi * 180 * np.arange(12 * fs) / fs)   # 雜訊加冷氣的 180 Hz
            for k in range(5):
                i = int((1 + 2.1 * k) * fs); t = np.arange(fs) / fs; a = rng.uniform(.5, 1)
                x[i:i + fs] += a * (.5 * np.exp(-2 * np.pi * f1 * z * t) * np.sin(2 * np.pi * f1 * t) + .3 * np.exp(-2 * np.pi * f2 * z * t) * np.sin(2 * np.pi * f2 * t + 1) + .2 * np.exp(-2 * np.pi * f3 * z * t) * np.sin(2 * np.pi * f3 * t)) + .4 * np.exp(-t / .002) * rng.normal(0, 1, fs)
            r = analyse(x, fs, cond); e = [abs(a / b - 1) * 100 if a else 99 for a, b in zip(r, (f1, f2))]; print(f'  設定 {f1}、{f2} Hz，誤差 {e[0]:.3f}%、{e[1]:.3f}%'); bad += max(e) > .2
    print('自我測試', '沒過' if bad else '通過（誤差都在 0.2% 內）'); return bad


if __name__ == '__main__':
    if sys.argv[1] == '自我測試': sys.exit(int(selftest()))
    fs, x = load(sys.argv[1]); print(f'取樣 {fs} Hz，{len(x) / fs:.1f} 秒'); analyse(x, fs, '膠' if len(sys.argv) > 2 else 'M5')
