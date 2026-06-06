"""
預金計算自動化スクリプト
対象サイト: https://keisan.casio.jp/exec/system/1254841870
Excelからデータを読み込み、ブラウザで計算を繰り返し実行する
計算結果の表をCSVファイルに保存する
"""
import csv
import os
import openpyxl
from playwright.sync_api import sync_playwright

# ---- 設定 ----
EXCEL_FILE = r"C:\Users\matsu\OneDrive\デスクトップ\ウェブ画面入力\預金.xlsx"
URL = "https://keisan.casio.jp/exec/system/1254841870"
VIDEO_DIR = "."
CSV_DIR = "results"

# 利息端数のマッピング (Excelの値 → サイトのoption value)
# 0=切捨て / 1=四捨五入 / 2=切上げ
RISOKU_HASU_MAP = {0: "-1", 1: "0", 2: "1"}

# 複利方式のラジオボタンID (Excelの値 → ラジオボタンID)
# 1=年1回 / 2=年6回 / 3=年12回
FUKURI_MAP = {1: "var_k1_radio", 2: "var_k2_radio", 3: "var_k3_radio"}

# 利息組み込みのラジオボタンID (Excelの値 → ラジオボタンID)
# 1=あり(開始時) / 2=なし(期末)
SWIN_MAP = {1: "var_swin1_radio", 2: "var_swin2_radio"}

# 課税方式のラジオボタンID (Excelの値 → ラジオボタンID)
# 1=非課税 / 2=課税あり
KAZEI_MAP = {1: "var_st1_radio", 2: "var_st2_radio"}


def read_excel(file_path):
    """Excelファイルを読み込み、データ行のリストを返す"""
    wb = openpyxl.load_workbook(file_path, data_only=True)
    ws = wb.active
    rows = []
    for row in ws.iter_rows(min_row=2, values_only=True):
        if any(cell is not None for cell in row):
            rows.append(list(row))
    wb.close()
    return rows


def check_radio(page, radio_id):
    """CSSで非表示になっているラジオボタンをJavaScript経由でチェック"""
    page.evaluate(f"document.getElementById('{radio_id}').checked = true")


def save_result_csv(page, case_number):
    """計算結果テーブルをCSVに保存する"""
    os.makedirs(CSV_DIR, exist_ok=True)

    # 結果テーブル（4番目のtable要素）を取得
    tables = page.query_selector_all("table")
    result_table = tables[3]
    rows = result_table.query_selector_all("tr")

    # ヘッダー行（1行目）はth/tdが複数行にわたるため結合して生成
    header = ["月数", "年数", "元金", "繰入後元金", "利息", "税引後利息", "税引後元利合計", "実質利率"]

    csv_path = os.path.join(CSV_DIR, f"預金計算結果_ケース{case_number}.csv")
    with open(csv_path, "w", newline="", encoding="utf-8-sig") as f:
        writer = csv.writer(f)
        writer.writerow(header)
        for row in rows[1:]:  # 1行目はヘッダーなのでスキップ
            cells = row.query_selector_all("td, th")
            writer.writerow([c.inner_text().strip() for c in cells])

    print(f"  -> CSV保存: {csv_path}")
    return csv_path


def run():
    data = read_excel(EXCEL_FILE)
    print(f"Excelから {len(data)} 件のデータを読み込みました")

    with sync_playwright() as p:
        browser = p.chromium.launch(headless=False)
        context = browser.new_context(
            record_video_dir=VIDEO_DIR,
            record_video_size={"width": 1280, "height": 720},
        )
        page = context.new_page()
        page.goto(URL)
        page.wait_for_load_state("load")

        for i, row in enumerate(data):
            var_r       = str(row[0])   # [A] 利率(%)
            risoku_hasu = int(row[1])   # [B] 利息端数
            var_t       = str(row[2])   # [C] 期間(年)
            var_pmt     = str(row[3])   # [D] 定期積立額
            var_pv      = str(row[4])   # [E] 元本
            fukuri      = int(row[5])   # [F] 複利方式
            swin        = int(row[6])   # [G] 利息組み込み
            kazei       = int(row[7])   # [H] 課税方式
            var_rt0     = str(row[8])   # [I] 税率(%)

            print(f"\n[{i+1}件目] 利率={var_r}% 期間={var_t}年 元本={var_pv}万円 積立={var_pmt}万円")

            # クリア
            page.click("#clearbtn")
            page.wait_for_timeout(300)

            # 利率
            page.fill('input[name="var_r"]', var_r)

            # 利息端数（ドロップダウン）
            page.select_option('select[name="var_swr"]', value=RISOKU_HASU_MAP[risoku_hasu])

            # 期間
            page.fill('input[name="var_t"]', var_t)

            # 定期積立額
            page.fill('input[name="var_PMT"]', var_pmt)

            # 元本
            page.fill('input[name="var_PV"]', var_pv)

            # 複利方式（ラジオボタン）
            check_radio(page, FUKURI_MAP[fukuri])

            # 利息組み込み（ラジオボタン）
            check_radio(page, SWIN_MAP[swin])

            # 課税方式（ラジオボタン）
            check_radio(page, KAZEI_MAP[kazei])

            # 税率
            page.fill('input[name="var_rt0"]', var_rt0)

            # 計算実行
            page.click("#executebtn")
            page.wait_for_load_state("load")

            print(f"  -> 計算完了")

            # 結果テーブルをCSV保存
            save_result_csv(page, i + 1)

        print("\n全件処理完了しました")
        context.close()
        browser.close()

        videos = [f for f in os.listdir(VIDEO_DIR) if f.endswith(".webm")]
        if videos:
            latest = max(videos, key=lambda f: os.path.getmtime(os.path.join(VIDEO_DIR, f)))
            print(f"録画保存: {VIDEO_DIR}\\{latest}")


if __name__ == "__main__":
    run()
