#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
日本の税収(一般会計)と名目GNIの分析スクリプト
1994年度以降のデータを分析し、可視化します

データソース:
- 一般会計税収: 財務省 https://www.mof.go.jp/tax_policy/summary/condition/
- 名目GNI: 内閣府ESRI https://www.esri.cao.go.jp/jp/sna/

使用方法:
1. 上記ソースからデータをダウンロード
2. data/ディレクトリに配置
3. このスクリプトを実行

作成日: 2025年1月
"""

import pandas as pd
import matplotlib.pyplot as plt
import numpy as np
from pathlib import Path
import warnings
warnings.filterwarnings('ignore')

# 日本語フォントの設定(環境に応じて調整)
plt.rcParams['font.sans-serif'] = ['DejaVu Sans', 'Arial Unicode MS', 'Hiragino Sans']
plt.rcParams['axes.unicode_minus'] = False


def load_tax_revenue_data(file_path):
    """
    財務省の税収データを読み込む

    Parameters:
    -----------
    file_path : str
        税収データファイルのパス

    Returns:
    --------
    pd.DataFrame
        年度と税収のデータフレーム
    """
    # ファイル形式に応じて読み込み
    if file_path.endswith('.csv'):
        df = pd.read_csv(file_path, encoding='utf-8-sig')
    elif file_path.endswith('.xlsx') or file_path.endswith('.xls'):
        df = pd.read_excel(file_path)
    else:
        raise ValueError("Unsupported file format. Use CSV or Excel.")

    # 列名を標準化(実際のデータに応じて調整が必要)
    # 想定: '年度', '税収'などの列がある
    if '年度' in df.columns and '税収' in df.columns:
        df = df[['年度', '税収']].copy()
    else:
        print("警告: 想定される列名が見つかりません。列名を確認してください。")
        print(f"利用可能な列: {df.columns.tolist()}")

    # 1994年度以降のデータに絞る
    df = df[df['年度'] >= 1994].copy()

    return df


def load_gni_data(file_path):
    """
    内閣府のGNIデータを読み込む

    Parameters:
    -----------
    file_path : str
        GNIデータファイルのパス

    Returns:
    --------
    pd.DataFrame
        年度とGNIのデータフレーム
    """
    # ファイル形式に応じて読み込み
    if file_path.endswith('.csv'):
        df = pd.read_csv(file_path, encoding='utf-8-sig')
    elif file_path.endswith('.xlsx') or file_path.endswith('.xls'):
        # 国民経済計算のExcelファイルは複数シートがある
        df = pd.read_excel(file_path, sheet_name=0)  # シート名を適宜調整
    else:
        raise ValueError("Unsupported file format. Use CSV or Excel.")

    # 列名を標準化(実際のデータに応じて調整が必要)
    # 想定: '年度'または'年', 'GNI'または'国民総所得'などの列がある
    if '年度' in df.columns or '年' in df.columns:
        year_col = '年度' if '年度' in df.columns else '年'
        # GNI列を探す
        gni_col = None
        for col in df.columns:
            if 'GNI' in col or '国民総所得' in col or '国民総所得(名目)' in col:
                gni_col = col
                break

        if gni_col:
            df = df[[year_col, gni_col]].copy()
            df.columns = ['年度', 'GNI']
        else:
            print("警告: GNI列が見つかりません。列名を確認してください。")
            print(f"利用可能な列: {df.columns.tolist()}")
    else:
        print("警告: 想定される列名が見つかりません。列名を確認してください。")
        print(f"利用可能な列: {df.columns.tolist()}")

    # 1994年度以降のデータに絞る
    df = df[df['年度'] >= 1994].copy()

    return df


def create_sample_data():
    """
    サンプルデータを作成(テスト用)
    実際のデータをダウンロードする前に動作確認するため
    """
    years = list(range(1994, 2024))

    # サンプル税収データ(概算値)
    tax_revenue = [
        54.0, 51.9, 52.1, 53.9, 49.4, 47.2, 50.7,  # 1994-2000
        47.9, 43.8, 43.3, 45.6, 49.1, 51.0, 53.5,  # 2001-2007
        44.3, 38.7, 41.5, 42.8, 42.3, 43.1, 47.0,  # 2008-2014
        56.3, 55.5, 58.8, 60.4, 58.4, 60.8, 63.9,  # 2015-2021
        71.1, 72.1, 74.0  # 2022-2024(推定)
    ]

    # サンプルGNIデータ(概算値)
    gni = [
        500, 510, 520, 530, 525, 520, 530,  # 1994-2000
        535, 532, 530, 535, 540, 545, 550,  # 2001-2007
        545, 535, 540, 545, 550, 555, 560,  # 2008-2014
        565, 570, 575, 580, 585, 590, 600,  # 2015-2021
        610, 620, 630  # 2022-2024(推定)
    ]

    df_tax = pd.DataFrame({'年度': years, '税収': tax_revenue})
    df_gni = pd.DataFrame({'年度': years, 'GNI': gni})

    return df_tax, df_gni


def merge_and_calculate(df_tax, df_gni):
    """
    税収とGNIデータをマージして比率を計算

    Parameters:
    -----------
    df_tax : pd.DataFrame
        税収データ
    df_gni : pd.DataFrame
        GNIデータ

    Returns:
    --------
    pd.DataFrame
        統合されたデータフレーム(税収/GNI比率含む)
    """
    # データのマージ
    df = pd.merge(df_tax, df_gni, on='年度', how='inner')

    # 比率の計算
    df['税収/GNI比率(%)'] = (df['税収'] / df['GNI']) * 100

    # 小数点以下2桁に丸める
    df['税収/GNI比率(%)'] = df['税収/GNI比率(%)'].round(2)

    return df


def plot_analysis(df, output_dir='output'):
    """
    分析結果を可視化

    Parameters:
    -----------
    df : pd.DataFrame
        分析データ
    output_dir : str
        出力ディレクトリ
    """
    # 出力ディレクトリの作成
    Path(output_dir).mkdir(exist_ok=True)

    # 図1: 税収とGNIの推移
    fig, ax1 = plt.subplots(figsize=(14, 7))

    ax1.plot(df['年度'], df['税収'], 'b-o', label='一般会計税収', linewidth=2, markersize=4)
    ax1.plot(df['年度'], df['GNI'], 'g-s', label='名目GNI', linewidth=2, markersize=4)
    ax1.set_xlabel('年度', fontsize=12)
    ax1.set_ylabel('金額(兆円)', fontsize=12)
    ax1.legend(loc='upper left', fontsize=10)
    ax1.grid(True, alpha=0.3)
    ax1.set_title('日本の一般会計税収と名目GNIの推移(1994年度〜)', fontsize=14, fontweight='bold')

    # 主要なイベントをマーク
    events = {
        1997: '消費税5%',
        2008: 'リーマン\nショック',
        2011: '東日本\n大震災',
        2014: '消費税8%',
        2019: '消費税10%',
        2020: 'COVID-19'
    }

    for year, event in events.items():
        if year in df['年度'].values:
            ax1.axvline(x=year, color='red', linestyle='--', alpha=0.3, linewidth=1)
            ax1.text(year, ax1.get_ylim()[1] * 0.95, event,
                    fontsize=8, ha='center', va='top', color='red')

    plt.tight_layout()
    plt.savefig(f'{output_dir}/税収_GNI_推移.png', dpi=300, bbox_inches='tight')
    print(f"グラフを保存しました: {output_dir}/税収_GNI_推移.png")

    # 図2: 税収/GNI比率の推移
    fig, ax2 = plt.subplots(figsize=(14, 7))

    ax2.plot(df['年度'], df['税収/GNI比率(%)'], 'r-^', linewidth=2, markersize=5)
    ax2.set_xlabel('年度', fontsize=12)
    ax2.set_ylabel('税収/GNI比率(%)', fontsize=12)
    ax2.grid(True, alpha=0.3)
    ax2.set_title('税収/名目GNI比率の推移(1994年度〜)', fontsize=14, fontweight='bold')

    # 平均値の線を追加
    mean_ratio = df['税収/GNI比率(%)'].mean()
    ax2.axhline(y=mean_ratio, color='blue', linestyle='--', alpha=0.5, linewidth=1.5)
    ax2.text(df['年度'].iloc[-1], mean_ratio, f'  平均: {mean_ratio:.2f}%',
            fontsize=10, va='center', color='blue')

    # イベントマーク
    for year, event in events.items():
        if year in df['年度'].values:
            ax2.axvline(x=year, color='red', linestyle='--', alpha=0.3, linewidth=1)

    plt.tight_layout()
    plt.savefig(f'{output_dir}/税収_GNI比率_推移.png', dpi=300, bbox_inches='tight')
    print(f"グラフを保存しました: {output_dir}/税収_GNI比率_推移.png")

    # 図3: 総合グラフ(2軸)
    fig, ax1 = plt.subplots(figsize=(14, 8))

    # 左軸: 税収とGNI
    ax1.plot(df['年度'], df['税収'], 'b-o', label='一般会計税収', linewidth=2, markersize=4)
    ax1.plot(df['年度'], df['GNI'], 'g-s', label='名目GNI', linewidth=2, markersize=4)
    ax1.set_xlabel('年度', fontsize=12)
    ax1.set_ylabel('金額(兆円)', fontsize=12, color='black')
    ax1.tick_params(axis='y', labelcolor='black')
    ax1.legend(loc='upper left', fontsize=10)
    ax1.grid(True, alpha=0.3)

    # 右軸: 比率
    ax2 = ax1.twinx()
    ax2.plot(df['年度'], df['税収/GNI比率(%)'], 'r-^',
            label='税収/GNI比率', linewidth=2, markersize=5, alpha=0.7)
    ax2.set_ylabel('税収/GNI比率(%)', fontsize=12, color='red')
    ax2.tick_params(axis='y', labelcolor='red')
    ax2.legend(loc='upper right', fontsize=10)

    ax1.set_title('日本の税収・GNI・税収/GNI比率の総合推移(1994年度〜)',
                 fontsize=14, fontweight='bold')

    plt.tight_layout()
    plt.savefig(f'{output_dir}/総合推移グラフ.png', dpi=300, bbox_inches='tight')
    print(f"グラフを保存しました: {output_dir}/総合推移グラフ.png")

    plt.close('all')


def generate_summary_stats(df):
    """
    要約統計量を生成

    Parameters:
    -----------
    df : pd.DataFrame
        分析データ

    Returns:
    --------
    dict
        要約統計量
    """
    stats = {
        '期間': f"{df['年度'].min()}年度〜{df['年度'].max()}年度",
        '税収_最小': f"{df['税収'].min():.1f}兆円({df[df['税収'] == df['税収'].min()]['年度'].values[0]}年度)",
        '税収_最大': f"{df['税収'].max():.1f}兆円({df[df['税収'] == df['税収'].max()]['年度'].values[0]}年度)",
        '税収_平均': f"{df['税収'].mean():.1f}兆円",
        'GNI_最小': f"{df['GNI'].min():.1f}兆円({df[df['GNI'] == df['GNI'].min()]['年度'].values[0]}年度)",
        'GNI_最大': f"{df['GNI'].max():.1f}兆円({df[df['GNI'] == df['GNI'].max()]['年度'].values[0]}年度)",
        'GNI_平均': f"{df['GNI'].mean():.1f}兆円",
        '比率_最小': f"{df['税収/GNI比率(%)'].min():.2f}%({df[df['税収/GNI比率(%)'] == df['税収/GNI比率(%)'].min()]['年度'].values[0]}年度)",
        '比率_最大': f"{df['税収/GNI比率(%)'].max():.2f}%({df[df['税収/GNI比率(%)'] == df['税収/GNI比率(%)'].max()]['年度'].values[0]}年度)",
        '比率_平均': f"{df['税収/GNI比率(%)'].mean():.2f}%",
    }

    return stats


def save_results(df, stats, output_dir='output'):
    """
    分析結果を保存

    Parameters:
    -----------
    df : pd.DataFrame
        分析データ
    stats : dict
        要約統計量
    output_dir : str
        出力ディレクトリ
    """
    # 出力ディレクトリの作成
    Path(output_dir).mkdir(exist_ok=True)

    # CSVで保存
    csv_path = f'{output_dir}/分析結果_税収_GNI.csv'
    df.to_csv(csv_path, index=False, encoding='utf-8-sig')
    print(f"\nCSVファイルを保存しました: {csv_path}")

    # Excelで保存
    excel_path = f'{output_dir}/分析結果_税収_GNI.xlsx'
    with pd.ExcelWriter(excel_path, engine='openpyxl') as writer:
        df.to_excel(writer, sheet_name='データ', index=False)

        # 要約統計シート
        stats_df = pd.DataFrame(list(stats.items()), columns=['項目', '値'])
        stats_df.to_excel(writer, sheet_name='要約統計', index=False)

    print(f"Excelファイルを保存しました: {excel_path}")

    # 要約統計をテキストで保存
    txt_path = f'{output_dir}/要約統計.txt'
    with open(txt_path, 'w', encoding='utf-8') as f:
        f.write("=" * 60 + "\n")
        f.write("日本の税収(一般会計)と名目GNIの分析結果\n")
        f.write("=" * 60 + "\n\n")

        f.write("【要約統計量】\n")
        f.write("-" * 60 + "\n")
        for key, value in stats.items():
            f.write(f"{key:15s}: {value}\n")

        f.write("\n" + "=" * 60 + "\n")
        f.write("データソース:\n")
        f.write("  - 一般会計税収: 財務省\n")
        f.write("  - 名目GNI: 内閣府経済社会総合研究所\n")
        f.write("=" * 60 + "\n")

    print(f"要約統計を保存しました: {txt_path}")


def main():
    """
    メイン処理
    """
    print("=" * 60)
    print("日本の税収(一般会計)と名目GNIの分析")
    print("=" * 60)

    # データディレクトリの確認
    data_dir = Path('data')

    # 実データが存在するか確認
    tax_file = None
    gni_file = None

    if data_dir.exists():
        # 税収ファイルを探す
        for ext in ['*.csv', '*.xlsx', '*.xls']:
            tax_files = list(data_dir.glob(f'*税収*{ext}'))
            if tax_files:
                tax_file = tax_files[0]
                break

        # GNIファイルを探す
        for ext in ['*.csv', '*.xlsx', '*.xls']:
            gni_files = list(data_dir.glob(f'*GNI*{ext}')) + \
                       list(data_dir.glob(f'*国民経済*{ext}'))
            if gni_files:
                gni_file = gni_files[0]
                break

    # データの読み込み
    if tax_file and gni_file:
        print(f"\n実データを使用します:")
        print(f"  税収データ: {tax_file}")
        print(f"  GNIデータ: {gni_file}")

        try:
            df_tax = load_tax_revenue_data(str(tax_file))
            df_gni = load_gni_data(str(gni_file))
            print("\nデータの読み込みに成功しました。")
        except Exception as e:
            print(f"\nエラー: データの読み込みに失敗しました: {e}")
            print("サンプルデータを使用します。")
            df_tax, df_gni = create_sample_data()
    else:
        print("\n注意: 実データが見つかりません。")
        print("data/ディレクトリにデータファイルを配置してください。")
        print("サンプルデータを使用して処理を継続します。\n")
        df_tax, df_gni = create_sample_data()

    # データの表示
    print("\n【税収データ(最初の5行)】")
    print(df_tax.head())
    print(f"\nデータ件数: {len(df_tax)}件")

    print("\n【GNIデータ(最初の5行)】")
    print(df_gni.head())
    print(f"\nデータ件数: {len(df_gni)}件")

    # データのマージと計算
    print("\n税収/GNI比率を計算中...")
    df = merge_and_calculate(df_tax, df_gni)

    print("\n【統合データ(最初の10行)】")
    print(df.head(10))

    print("\n【統合データ(最後の10行)】")
    print(df.tail(10))

    # 要約統計量の生成
    print("\n要約統計量を生成中...")
    stats = generate_summary_stats(df)

    print("\n【要約統計量】")
    print("-" * 60)
    for key, value in stats.items():
        print(f"{key:15s}: {value}")
    print("-" * 60)

    # グラフの作成
    print("\nグラフを作成中...")
    plot_analysis(df)

    # 結果の保存
    print("\n結果を保存中...")
    save_results(df, stats)

    print("\n" + "=" * 60)
    print("分析が完了しました!")
    print("結果は output/ ディレクトリに保存されています。")
    print("=" * 60)


if __name__ == '__main__':
    main()
