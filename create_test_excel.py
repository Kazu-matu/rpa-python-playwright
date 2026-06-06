"""テスト用Excelファイルを生成するスクリプト"""
import openpyxl
from openpyxl.styles import Font, PatternFill, Alignment

OUTPUT_FILE = "預金計算.xlsx"

# ヘッダー定義（PADのExcelData列順に対応）
# [0]利率  [1]利息端数  [2]期間  [3]定期積立額  [4]元本  [5]複利方式  [6]利息組み込み  [7]課税方式  [8]税率
HEADERS = ["利率(%)", "利息端数", "期間(年)", "定期積立額(万円)", "元本(万円)", "複利方式", "利息組み込み", "課税方式", "税率(%)"]

# 利息端数: 0=切捨て  1=四捨五入  2=切上げ
# 複利方式: 1=年1回  2=年6回  3=年12回
# 利息組み込み: 1=あり(開始時)  2=なし(期末)
# 課税方式: 1=非課税  2=課税あり

TEST_DATA = [
    [3,   0, 2, 10, 40,  1, 1, 2, 20.315],   # ケース1: 基本パターン
    [1.5, 1, 5, 5,  100, 2, 2, 2, 20.315],   # ケース2: 四捨五入・年6回複利
    [0.5, 2, 3, 0,  200, 3, 1, 1, 0],        # ケース3: 切上げ・年12回・非課税
]

wb = openpyxl.Workbook()
ws = wb.active
ws.title = "預金計算データ"

# ヘッダー行のスタイル
header_fill = PatternFill(start_color="4472C4", end_color="4472C4", fill_type="solid")
header_font = Font(color="FFFFFF", bold=True)

for col, header in enumerate(HEADERS, start=1):
    cell = ws.cell(row=1, column=col, value=header)
    cell.fill = header_fill
    cell.font = header_font
    cell.alignment = Alignment(horizontal="center")

# データ行
for row_idx, row_data in enumerate(TEST_DATA, start=2):
    for col_idx, value in enumerate(row_data, start=1):
        ws.cell(row=row_idx, column=col_idx, value=value)

# 列幅調整
col_widths = [12, 12, 12, 18, 14, 12, 16, 12, 12]
for col, width in enumerate(col_widths, start=1):
    ws.column_dimensions[openpyxl.utils.get_column_letter(col)].width = width

wb.save(OUTPUT_FILE)
print(f"テスト用Excelを作成しました: {OUTPUT_FILE}")
print(f"\n利息端数: 0=切捨て / 1=四捨五入 / 2=切上げ")
print(f"複利方式: 1=年1回 / 2=年6回 / 3=年12回")
print(f"利息組み込み: 1=あり(開始時) / 2=なし(期末)")
print(f"課税方式: 1=非課税 / 2=課税あり")
