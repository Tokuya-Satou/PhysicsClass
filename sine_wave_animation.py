import numpy as np
import matplotlib.pyplot as plt
from matplotlib.animation import FuncAnimation
from matplotlib.widgets import Button

# 日本語フォントの設定 (Windows用)
plt.rcParams['font.family'] = 'Yu Gothic'

# --- 物理量の設定 ---
A = 1.0       # 振幅 (Amplitude)
lam = 4.0     # 波長 (Wavelength)
T = 2.0       # 周期 (Period)
v = lam / T   # 波の速さ (Wave speed)

k = 2 * np.pi / lam    # 波数
omega = 2 * np.pi / T  # 角振動数

# --- 空間・時間の初期設定 ---
x = np.linspace(0, 10, 500)
dt = 0.05  # 1コマあたりの時間変化
t = 0.0

# --- 描画のセットアップ ---
fig, ax = plt.subplots(figsize=(8, 5))
plt.subplots_adjust(bottom=0.25)  # ボタン用のスペースを確保

def get_wave_y(x, t):
    # 波の先端 x = v*t より右側 (x > v*t) では変位0
    return np.where(x <= v * t, -A * np.sin(k * x - omega * t), 0.0)

# 初期状態の波のプロット
line, = ax.plot(x, get_wave_y(x, t), lw=2, color='blue')
ax.set_ylim(-1.5 * A, 1.5 * A)
ax.set_xlim(0, 10)
ax.set_title("正弦波のアニメーション")
ax.set_xlabel("位置 x [m]")
ax.set_ylabel("変位 y [m]")
ax.grid(True)

# 時間を表示するテキスト
time_text = ax.text(0.02, 0.90, '', transform=ax.transAxes, fontsize=12)

# --- アニメーションの制御変数 ---
is_playing = True

# Snapshot ボタンで残した波形（残像）のリスト
snapshots = []

# --- アニメーション更新用関数 ---
def update(frame):
    global t, is_playing
    if is_playing:
        t += dt
        # グラフデータの更新
        line.set_ydata(get_wave_y(x, t))
        time_text.set_text(f'時刻 t = {t:.2f} s')
    return line, time_text

# アニメーションの作成（intervalはミリ秒単位で更新間隔を指定）
ani = FuncAnimation(fig, update, frames=None, interval=50, blit=False, cache_frame_data=False)

# --- ボタンの作成と配置 ---
# 左から順に [left, bottom, width, height] で指定
ax_toggle = plt.axes([0.07, 0.05, 0.13, 0.075]) # 再生/停止の切り替え
ax_prev  = plt.axes([0.215, 0.05, 0.13, 0.075])
ax_next  = plt.axes([0.36, 0.05, 0.13, 0.075])
ax_reset = plt.axes([0.505, 0.05, 0.13, 0.075])
ax_snap  = plt.axes([0.65, 0.05, 0.13, 0.075]) # 波形を残す
ax_clear = plt.axes([0.795, 0.05, 0.13, 0.075]) # 残した波形を消す

# 再生中は「停止」、停止中は「再生」と表示する
btn_toggle = Button(ax_toggle, '停止')
btn_prev  = Button(ax_prev, '◀ 戻る')
btn_next  = Button(ax_next, '進む ▶')
btn_reset = Button(ax_reset, 'リセット')
btn_snap  = Button(ax_snap, '波形を残す')
btn_clear = Button(ax_clear, '残像を消す')

# --- ボタンクリック時のコールバック関数 ---
def set_playing(playing):
    # 再生状態を切り替え、ボタンの表示もそろえる
    global is_playing
    is_playing = playing
    btn_toggle.label.set_text('停止' if playing else '再生')
    fig.canvas.draw_idle()

def toggle_play(event):
    set_playing(not is_playing)

def prev_step(event):
    global t, is_playing
    set_playing(False)  # コマ送り時は自動再生を停止
    t -= dt
    if t < 0:
        t = 0
    line.set_ydata(get_wave_y(x, t))
    time_text.set_text(f'時刻 t = {t:.2f} s')
    fig.canvas.draw_idle()

def next_step(event):
    global t, is_playing
    set_playing(False)  # コマ送り時は自動再生を停止
    t += dt
    line.set_ydata(get_wave_y(x, t))
    time_text.set_text(f'時刻 t = {t:.2f} s')
    fig.canvas.draw_idle()

def reset(event):
    global t, is_playing
    set_playing(False)  # リセット時は自動再生を停止
    t = 0.0
    clear_snapshots(None)  # リセット時は残像も消す
    line.set_ydata(get_wave_y(x, t))
    time_text.set_text(f'時刻 t = {t:.2f} s')
    fig.canvas.draw_idle()

def snapshot(event):
    # 現在の波形を灰色の線として残す（現在の波より奥に描く）
    snap, = ax.plot(x, get_wave_y(x, t), lw=1.5, color='gray', alpha=0.6, zorder=1)
    snapshots.append(snap)
    fig.canvas.draw_idle()

def clear_snapshots(event):
    # 残した波形をすべて消す
    for snap in snapshots:
        snap.remove()
    snapshots.clear()
    fig.canvas.draw_idle()

# ボタンと関数を紐付け
btn_toggle.on_clicked(toggle_play)
btn_prev.on_clicked(prev_step)
btn_next.on_clicked(next_step)
btn_reset.on_clicked(reset)
btn_snap.on_clicked(snapshot)
btn_clear.on_clicked(clear_snapshots)

plt.show()
