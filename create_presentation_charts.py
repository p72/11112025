#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
プレゼンテーション用グラフ作成スクリプト
"""

import pandas as pd
import matplotlib.pyplot as plt
import matplotlib.patches as mpatches
from pathlib import Path

# 日本語フォントの設定
plt.rcParams['font.family'] = 'DejaVu Sans'
plt.rcParams['axes.unicode_minus'] = False
plt.rcParams['figure.facecolor'] = 'white'
plt.rcParams['axes.facecolor'] = 'white'

# データの読み込み
df = pd.read_csv('data/tax_gni_data.csv')

# 出力ディレクトリの作成
output_dir = Path('presentation')
output_dir.mkdir(exist_ok=True)

# スタイル設定
COLORS = {
    'tax': '#2E86AB',      # 青
    'gni': '#A23B72',      # 紫
    'ratio': '#F18F01',    # オレンジ
    'event': '#C73E1D',    # 赤
    'grid': '#CCCCCC'
}

# 主要イベント
events = {
    1997: {'label': 'Consumption Tax 5%', 'label_ja': '消費税5%'},
    2008: {'label': 'Lehman Shock', 'label_ja': 'リーマンショック'},
    2011: {'label': 'Great East Japan\nEarthquake', 'label_ja': '東日本大震災'},
    2014: {'label': 'Consumption Tax 8%', 'label_ja': '消費税8%'},
    2019: {'label': 'Consumption Tax 10%', 'label_ja': '消費税10%'},
    2020: {'label': 'COVID-19', 'label_ja': 'COVID-19'}
}

print("Creating presentation charts...")

# ========== Chart 1: Tax Revenue and GNI Trends ==========
print("Chart 1: Tax Revenue and GNI Trends")
fig, ax = plt.subplots(figsize=(16, 9))

# データプロット
line1 = ax.plot(df['年度'], df['税収'],
               color=COLORS['tax'], linewidth=3, marker='o', markersize=6,
               label='General Account Tax Revenue', zorder=3)
line2 = ax.plot(df['年度'], df['GNI'],
               color=COLORS['gni'], linewidth=3, marker='s', markersize=6,
               label='Nominal GNI', zorder=3)

# 軸設定
ax.set_xlabel('Fiscal Year', fontsize=16, fontweight='bold')
ax.set_ylabel('Amount (Trillion Yen)', fontsize=16, fontweight='bold')
ax.set_title('Japan: Tax Revenue & Nominal GNI Trends (1994-2024)',
            fontsize=20, fontweight='bold', pad=20)

# グリッド
ax.grid(True, alpha=0.3, linestyle='--', color=COLORS['grid'], zorder=1)
ax.set_axisbelow(True)

# イベントマーカー
for year, event_info in events.items():
    if year in df['年度'].values:
        ax.axvline(x=year, color=COLORS['event'], linestyle=':', alpha=0.5, linewidth=2, zorder=2)
        y_pos = ax.get_ylim()[1] * 0.95
        ax.text(year, y_pos, event_info['label'],
               fontsize=9, ha='center', va='top', color=COLORS['event'],
               bbox=dict(boxstyle='round,pad=0.3', facecolor='white', edgecolor=COLORS['event'], alpha=0.7))

# 凡例
ax.legend(loc='upper left', fontsize=13, framealpha=0.9)

# レイアウト調整
plt.tight_layout()
plt.savefig(output_dir / '01_tax_gni_trends.png', dpi=300, bbox_inches='tight')
print(f"  Saved: {output_dir / '01_tax_gni_trends.png'}")
plt.close()

# ========== Chart 2: Tax/GNI Ratio Trends ==========
print("Chart 2: Tax/GNI Ratio Trends")
fig, ax = plt.subplots(figsize=(16, 9))

# データプロット
line = ax.plot(df['年度'], df['税収/GNI比率(%)'],
              color=COLORS['ratio'], linewidth=3, marker='^', markersize=7,
              label='Tax/GNI Ratio', zorder=3)

# 平均線
mean_ratio = df['税収/GNI比率(%)'].mean()
ax.axhline(y=mean_ratio, color='blue', linestyle='--', alpha=0.6, linewidth=2, zorder=2)
ax.text(df['年度'].iloc[-1] + 0.5, mean_ratio, f'Average: {mean_ratio:.2f}%',
       fontsize=12, va='center', color='blue',
       bbox=dict(boxstyle='round,pad=0.5', facecolor='white', edgecolor='blue', alpha=0.8))

# 軸設定
ax.set_xlabel('Fiscal Year', fontsize=16, fontweight='bold')
ax.set_ylabel('Ratio (%)', fontsize=16, fontweight='bold')
ax.set_title('Japan: Tax Revenue / Nominal GNI Ratio (1994-2024)',
            fontsize=20, fontweight='bold', pad=20)

# グリッド
ax.grid(True, alpha=0.3, linestyle='--', color=COLORS['grid'], zorder=1)
ax.set_axisbelow(True)

# イベントマーカー
for year, event_info in events.items():
    if year in df['年度'].values:
        ax.axvline(x=year, color=COLORS['event'], linestyle=':', alpha=0.5, linewidth=2, zorder=2)

# 最小・最大値のマーク
min_idx = df['税収/GNI比率(%)'].idxmin()
max_idx = df['税収/GNI比率(%)'].idxmax()

ax.plot(df.loc[min_idx, '年度'], df.loc[min_idx, '税収/GNI比率(%)'],
       'rv', markersize=12, zorder=4)
ax.annotate(f"Minimum: {df.loc[min_idx, '税収/GNI比率(%)']:.2f}%\n({int(df.loc[min_idx, '年度'])})",
           xy=(df.loc[min_idx, '年度'], df.loc[min_idx, '税収/GNI比率(%)']),
           xytext=(10, -30), textcoords='offset points',
           fontsize=11, color='red',
           bbox=dict(boxstyle='round,pad=0.5', facecolor='white', edgecolor='red'),
           arrowprops=dict(arrowstyle='->', color='red', lw=2))

ax.plot(df.loc[max_idx, '年度'], df.loc[max_idx, '税収/GNI比率(%)'],
       'g^', markersize=12, zorder=4)
ax.annotate(f"Maximum: {df.loc[max_idx, '税収/GNI比率(%)']:.2f}%\n({int(df.loc[max_idx, '年度'])})",
           xy=(df.loc[max_idx, '年度'], df.loc[max_idx, '税収/GNI比率(%)']),
           xytext=(10, 30), textcoords='offset points',
           fontsize=11, color='green',
           bbox=dict(boxstyle='round,pad=0.5', facecolor='white', edgecolor='green'),
           arrowprops=dict(arrowstyle='->', color='green', lw=2))

# 凡例
ax.legend(loc='upper left', fontsize=13, framealpha=0.9)

# レイアウト調整
plt.tight_layout()
plt.savefig(output_dir / '02_ratio_trends.png', dpi=300, bbox_inches='tight')
print(f"  Saved: {output_dir / '02_ratio_trends.png'}")
plt.close()

# ========== Chart 3: Comprehensive View (Dual Axis) ==========
print("Chart 3: Comprehensive View")
fig, ax1 = plt.subplots(figsize=(16, 9))

# 左軸: 税収とGNI
line1 = ax1.plot(df['年度'], df['税収'],
                color=COLORS['tax'], linewidth=2.5, marker='o', markersize=5,
                label='Tax Revenue', zorder=3)
line2 = ax1.plot(df['年度'], df['GNI'],
                color=COLORS['gni'], linewidth=2.5, marker='s', markersize=5,
                label='Nominal GNI', zorder=3)

ax1.set_xlabel('Fiscal Year', fontsize=16, fontweight='bold')
ax1.set_ylabel('Amount (Trillion Yen)', fontsize=16, fontweight='bold', color='black')
ax1.tick_params(axis='y', labelcolor='black', labelsize=12)
ax1.grid(True, alpha=0.3, linestyle='--', color=COLORS['grid'], zorder=1)
ax1.set_axisbelow(True)

# 右軸: 比率
ax2 = ax1.twinx()
line3 = ax2.plot(df['年度'], df['税収/GNI比率(%)'],
                color=COLORS['ratio'], linewidth=2.5, marker='^', markersize=5,
                label='Tax/GNI Ratio', alpha=0.8, zorder=3)

ax2.set_ylabel('Ratio (%)', fontsize=16, fontweight='bold', color=COLORS['ratio'])
ax2.tick_params(axis='y', labelcolor=COLORS['ratio'], labelsize=12)

# タイトル
ax1.set_title('Japan: Comprehensive View - Tax Revenue, GNI & Ratio (1994-2024)',
             fontsize=20, fontweight='bold', pad=20)

# イベントマーカー
for year, event_info in events.items():
    if year in df['年度'].values:
        ax1.axvline(x=year, color=COLORS['event'], linestyle=':', alpha=0.4, linewidth=1.5, zorder=2)

# 凡例の統合
lines = line1 + line2 + line3
labels = [l.get_label() for l in lines]
ax1.legend(lines, labels, loc='upper left', fontsize=13, framealpha=0.9)

# レイアウト調整
plt.tight_layout()
plt.savefig(output_dir / '03_comprehensive_view.png', dpi=300, bbox_inches='tight')
print(f"  Saved: {output_dir / '03_comprehensive_view.png'}")
plt.close()

# ========== Chart 4: Period Comparison ==========
print("Chart 4: Period Comparison")
fig, axes = plt.subplots(2, 2, figsize=(16, 12))
fig.suptitle('Japan: Tax Revenue Analysis by Period', fontsize=22, fontweight='bold', y=0.995)

periods = [
    {'start': 1994, 'end': 2003, 'label': 'Post-Bubble Period\n(1994-2003)'},
    {'start': 2004, 'end': 2011, 'label': 'Recovery & Crisis Period\n(2004-2011)'},
    {'start': 2012, 'end': 2019, 'label': 'Abenomics Period\n(2012-2019)'},
    {'start': 2020, 'end': 2024, 'label': 'COVID-19 & Recovery\n(2020-2024)'}
]

for idx, (ax, period) in enumerate(zip(axes.flat, periods)):
    period_df = df[(df['年度'] >= period['start']) & (df['年度'] <= period['end'])]

    # 2軸プロット
    ax_r = ax.twinx()

    # 税収
    line1 = ax.plot(period_df['年度'], period_df['税収'],
                   color=COLORS['tax'], linewidth=2.5, marker='o', markersize=6,
                   label='Tax Revenue')

    # 比率
    line2 = ax_r.plot(period_df['年度'], period_df['税収/GNI比率(%)'],
                     color=COLORS['ratio'], linewidth=2.5, marker='^', markersize=6,
                     label='Tax/GNI Ratio', alpha=0.8)

    ax.set_xlabel('Fiscal Year', fontsize=12, fontweight='bold')
    ax.set_ylabel('Tax Revenue (Trillion Yen)', fontsize=11, fontweight='bold', color=COLORS['tax'])
    ax_r.set_ylabel('Ratio (%)', fontsize=11, fontweight='bold', color=COLORS['ratio'])

    ax.tick_params(axis='y', labelcolor=COLORS['tax'])
    ax_r.tick_params(axis='y', labelcolor=COLORS['ratio'])

    ax.set_title(period['label'], fontsize=14, fontweight='bold', pad=10)
    ax.grid(True, alpha=0.3, linestyle='--', color=COLORS['grid'])
    ax.set_axisbelow(True)

    # 統計情報
    avg_tax = period_df['税収'].mean()
    avg_ratio = period_df['税収/GNI比率(%)'].mean()

    stats_text = f"Avg Tax: {avg_tax:.1f}T Yen\nAvg Ratio: {avg_ratio:.2f}%"
    ax.text(0.05, 0.95, stats_text, transform=ax.transAxes,
           fontsize=10, va='top', ha='left',
           bbox=dict(boxstyle='round,pad=0.5', facecolor='white', edgecolor='gray', alpha=0.8))

    # 凡例
    lines = line1 + line2
    labels = [l.get_label() for l in lines]
    ax.legend(lines, labels, loc='lower right', fontsize=9, framealpha=0.9)

plt.tight_layout()
plt.savefig(output_dir / '04_period_comparison.png', dpi=300, bbox_inches='tight')
print(f"  Saved: {output_dir / '04_period_comparison.png'}")
plt.close()

# ========== Chart 5: Key Statistics Summary ==========
print("Chart 5: Key Statistics Summary")
fig, ax = plt.subplots(figsize=(14, 10))
ax.axis('off')

# タイトル
title_text = "Japan: Tax Revenue & GNI Analysis\nKey Statistics Summary (1994-2024)"
ax.text(0.5, 0.95, title_text, ha='center', va='top', fontsize=22, fontweight='bold',
       transform=ax.transAxes)

# 統計データの準備
stats = [
    ["Overall Period", f"{df['年度'].min():.0f} - {df['年度'].max():.0f}"],
    ["", ""],
    ["TAX REVENUE", ""],
    [f"  Minimum", f"{df['税収'].min():.1f} Trillion Yen ({df[df['税収']==df['税収'].min()]['年度'].values[0]:.0f})"],
    [f"  Maximum", f"{df['税収'].max():.1f} Trillion Yen ({df[df['税収']==df['税収'].max()]['年度'].values[0]:.0f})"],
    [f"  Average", f"{df['税収'].mean():.1f} Trillion Yen"],
    [f"  Growth (1994-2024)", f"{((df.iloc[-1]['税収'] / df.iloc[0]['税収'] - 1) * 100):.1f}%"],
    ["", ""],
    ["NOMINAL GNI", ""],
    [f"  Minimum", f"{df['GNI'].min():.1f} Trillion Yen ({df[df['GNI']==df['GNI'].min()]['年度'].values[0]:.0f})"],
    [f"  Maximum", f"{df['GNI'].max():.1f} Trillion Yen ({df[df['GNI']==df['GNI'].max()]['年度'].values[0]:.0f})"],
    [f"  Average", f"{df['GNI'].mean():.1f} Trillion Yen"],
    [f"  Growth (1994-2024)", f"{((df.iloc[-1]['GNI'] / df.iloc[0]['GNI'] - 1) * 100):.1f}%"],
    ["", ""],
    ["TAX/GNI RATIO", ""],
    [f"  Minimum", f"{df['税収/GNI比率(%)'].min():.2f}% ({df[df['税収/GNI比率(%)']==df['税収/GNI比率(%)'].min()]['年度'].values[0]:.0f})"],
    [f"  Maximum", f"{df['税収/GNI比率(%)'].max():.2f}% ({df[df['税収/GNI比率(%)']==df['税収/GNI比率(%)'].max()]['年度'].values[0]:.0f})"],
    [f"  Average", f"{df['税収/GNI比率(%)'].mean():.2f}%"],
]

# テーブルの作成
table = ax.table(cellText=stats, cellLoc='left', loc='center',
                colWidths=[0.5, 0.5],
                bbox=[0.1, 0.1, 0.8, 0.75])

table.auto_set_font_size(False)
table.set_fontsize(12)

# セルのスタイリング
for i, row in enumerate(stats):
    for j in range(2):
        cell = table[(i, j)]

        # ヘッダー行
        if i == 0 or row[0] in ["TAX REVENUE", "NOMINAL GNI", "TAX/GNI RATIO"]:
            cell.set_facecolor('#E8F4F8')
            cell.set_text_props(weight='bold', fontsize=13)
        # 空行
        elif row[0] == "":
            cell.set_facecolor('white')
            cell.set_height(0.03)
        # データ行
        else:
            cell.set_facecolor('white')

        cell.set_edgecolor('#CCCCCC')

# データソースの記載
source_text = "Data Source: Ministry of Finance (MOF), Cabinet Office ESRI"
ax.text(0.5, 0.02, source_text, ha='center', va='bottom', fontsize=10, style='italic',
       transform=ax.transAxes, color='gray')

plt.tight_layout()
plt.savefig(output_dir / '05_statistics_summary.png', dpi=300, bbox_inches='tight')
print(f"  Saved: {output_dir / '05_statistics_summary.png'}")
plt.close()

print("\n" + "="*60)
print("All presentation charts created successfully!")
print(f"Charts saved in: {output_dir}/")
print("="*60)
