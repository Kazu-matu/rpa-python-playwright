# rpa-python-playwright

Power Automate Desktop（PAD）の代替として、Python + Playwright でWebブラウザ操作を自動化するPOCプロジェクト。

## 概要

- PADのRPAフローをPython + Playwrightで再実装
- 生成AI（Claude）を活用してHTMLの解析・コード生成・ドキュメント作成を実施
- 計算結果をCSVに自動保存、操作を動画録画する機能を実装

## 実装済みフロー

| フロー | ファイル | 概要 |
|--------|---------|------|
| 日報入力自動化 | `daily_report.py` | ログイン → CSV読込 → 日報一括登録 |
| 預金計算自動化 | `yokin_keisan.py` | Excel読込 → カシオ計算サイトへ入力 → 結果CSV保存 |

## 必要環境

```
Python 3.x
playwright
openpyxl
```

```bash
pip install playwright openpyxl
playwright install chromium
```

## 実行方法

```bash
# 日報入力
python daily_report.py

# 預金計算
python yokin_keisan.py

# テスト用Excel作成
python create_test_excel.py
```

## フォルダ構成

```
├── daily_report.py          # 日報入力スクリプト
├── daily_report.csv         # 日報入力テストデータ
├── yokin_keisan.py          # 預金計算スクリプト
├── create_test_excel.py     # テスト用Excel生成スクリプト
├── 預金計算.xlsx             # 預金計算テストデータ
├── results/                 # 計算結果CSV出力フォルダ
├── recordings/              # 録画ファイル保存フォルダ
├── 仕様書.md                 # 日報入力自動化 仕様書
├── 預金計算自動化_仕様書.md   # 預金計算自動化 仕様書
└── POCテスト評価報告書.md     # POCテスト評価報告書
```

## ドキュメント

- [日報入力自動化 仕様書](仕様書.md)
- [預金計算自動化 仕様書](預金計算自動化_仕様書.md)
- [POCテスト評価報告書](POCテスト評価報告書.md)
