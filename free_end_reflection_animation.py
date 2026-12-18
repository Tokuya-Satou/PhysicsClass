import numpy as np
import matplotlib.pyplot as plt
from matplotlib.animation import FuncAnimation
from matplotlib.widgets import Button, RadioButtons

# 日本語フォントの設定 (Windows用)
plt.rcParams['font.family'] = 'Yu Gothic'

# --- 物理量の設定 ---
A = 1.0       # 振幅 (Amplitude)
lam = 4.0     # 波長 (Wavelength)
T = 2.0       # 周期 (Period)
v = lam / T   # 波の速さ (Wave speed)

k = 2 * np.pi / lam    # 波数
omega = 2 * np.pi / T  # 角振動数

L = 8.0       # 境界の位置 (Boundary position)

# --- 空間・時間の初期設定 ---
x = np.linspace(0, 10, 500)
dt = 0.05
t = 0.0

boundary_mode = '自由端'

# --- 波の関数 ---
def get_incident_y(x, t):
    if boundary_mode == '反射なし':
        condition = (x <= v * t)
    else:
        condition = (x <= v * t) & (x <= L)
    return np.where(condition, -A * np.sin(k * x - omega * t), 0.0)

def get_reflected_y(x, t):
    if boundary_mode == '反射なし':
        return np.zeros_like(x)
        
    condition = (x >= 2 * L - v * t) & (x <= L)
    if boundary_mode == '自由端':
        return np.where(condition, -A * np.sin(k * (2 * L - x) - omega * t), 0.0)
    elif boundary_mode == '固定端':
        # 固定端の場合は位相が反転するため符号を反転させる
        return np.where(condition, A * np.sin(k * (2 * L - x) - omega * t), 0.0)
    return np.zeros_like(x)

def get_composite_y(x, t):
    return get_incident_y(x, t) + get_reflected_y(x, t)

# --- 描画のセットアップ ---
fig, ax = plt.subplots(figsize=(10, 6))
plt.subplots_adjust(bottom=0.25, right=0.72)  # 右側にラジオボタン用のスペースを確保

# 各波のプロット初期化
line_in, = ax.plot(x, get_incident_y(x, t), lw=1.5, ls='--', color='green', label='入射波', alpha=0.7)
line_ref, = ax.plot(x, get_reflected_y(x, t), lw=1.5, ls='--', color='orange', label='反射波（自由端）', alpha=0.7)
line_comp, = ax.plot(x, get_composite_y(x, t), lw=2.5, color='blue', label='合成波')

# 境界の壁（x=L）の描画
wall_line = ax.axvline(L, color='red', lw=2, label=f'境界 (x={L})')

# グラフの装飾
ax.set_ylim(-2.5 * A, 2.5 * A)
ax.set_xlim(0, 10)
ax.set_title("波の反射のアニメーション")
ax.set_xlabel("位置 x [m]")
ax.set_ylabel("変位 y [m]")
ax.grid(True)
legend = ax.legend(loc='upper left')

# 時間を表示するテキスト（凡例と重ならないよう、グラフの外・ラジオボタンの上に置く）
time_text = fig.text(0.75, 0.70, f'時刻 t = {t:.2f} s', fontsize=12)

# --- アニメーションの制御変数 ---
is_playing = True

# Snapshot ボタンで残した波形（残像）のリスト
snapshots = []

# --- アニメーション更新用関数 ---
def update(frame):
    global t, is_playing
    if is_playing:
        t += dt
        update_lines()
    return line_in, line_ref, line_comp, time_text

def update_lines():
    line_in.set_ydata(get_incident_y(x, t))
    line_ref.set_ydata(get_reflected_y(x, t))
    line_comp.set_ydata(get_composite_y(x, t))
    time_text.set_text(f'時刻 t = {t:.2f} s')

# アニメーションの作成
ani = FuncAnimation(fig, update, frames=None, interval=50, blit=False, cache_frame_data=False)

# --- ボタンとラジオボタンの作成と配置 ---
ax_toggle = plt.axes([0.10, 0.05, 0.115, 0.075]) # 再生/停止の切り替え
ax_prev  = plt.axes([0.235, 0.05, 0.115, 0.075])
ax_next  = plt.axes([0.37, 0.05, 0.115, 0.075])
ax_reset = plt.axes([0.505, 0.05, 0.115, 0.075])
ax_snap  = plt.axes([0.64, 0.05, 0.115, 0.075]) # 波形を残す
ax_clear = plt.axes([0.775, 0.05, 0.115, 0.075]) # 残した波形を消す

ax_radio = plt.axes([0.75, 0.4, 0.24, 0.25], facecolor='lightgray')

# 再生中は「停止」、停止中は「再生」と表示する
btn_toggle = Button(ax_toggle, '停止')
btn_prev  = Button(ax_prev, '◀ 戻る')
btn_next  = Button(ax_next, '進む ▶')
btn_reset = Button(ax_reset, 'リセット')
btn_snap  = Button(ax_snap, '波形を残す')
btn_clear = Button(ax_clear, '残像を消す')

radio = RadioButtons(ax_radio, ('自由端', '固定端', '反射なし'))

# --- コールバック関数 ---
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
    set_playing(False)
    t -= dt
    if t < 0:
        t = 0
    update_lines()
    fig.canvas.draw_idle()

def next_step(event):
    global t, is_playing
    set_playing(False)
    t += dt
    update_lines()
    fig.canvas.draw_idle()

def reset(event):
    global t, is_playing
    set_playing(False)
    t = 0.0
    clear_snapshots(None)  # リセット時は残像も消す
    update_lines()
    fig.canvas.draw_idle()

def mode_changed(label):
    global boundary_mode, legend
    boundary_mode = label
    
    if boundary_mode == '自由端':
        wall_line.set_visible(True)
        wall_line.set_color('red')
        line_ref.set_label('反射波（自由端）')
    elif boundary_mode == '固定端':
        wall_line.set_visible(True)
        wall_line.set_color('black')
        line_ref.set_label('反射波（固定端）')
    else:
        wall_line.set_visible(False)
        line_ref.set_label('反射波（なし）')
    
    # legendを更新（一旦古いものを消す）
    legend.remove()
    legend = ax.legend(loc='upper left')
    
    update_lines()
    fig.canvas.draw_idle()

def snapshot(event):
    # 現在の合成波の波形を灰色の線として残す（凡例には出さない）
    snap, = ax.plot(x, get_composite_y(x, t), lw=1.5, color='gray', alpha=0.6, zorder=1)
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
radio.on_clicked(mode_changed)

plt.show()
