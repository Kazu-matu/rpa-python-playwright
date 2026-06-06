import csv
from playwright.sync_api import sync_playwright

CSV_FILE = "daily_report.csv"
VIDEO_DIR = "."


def run():
    with sync_playwright() as p:
        browser = p.chromium.launch(headless=False)

        # ビデオ録画を有効にしてコンテキストを作成
        context = browser.new_context(
            record_video_dir=VIDEO_DIR,
            record_video_size={"width": 1280, "height": 720},
        )
        page = context.new_page()

        # ログインページにアクセス
        page.goto("https://support.asahi-robo.jp/practice/login/")
        page.wait_for_load_state("networkidle")

        # ユーザーID・パスワード入力
        page.fill("#userid", "asahi")
        page.fill("#password", "asahi")

        # 利用規約チェックボックスをオン
        page.check("#agree")

        # ログインボタンを押す
        page.click("#submit")
        page.wait_for_load_state("networkidle")

        # CSVを読み込んで繰り返し入力
        with open(CSV_FILE, encoding="utf-8-sig", newline="") as f:
            reader = csv.DictReader(f)
            for i, row in enumerate(reader, start=1):
                employee_id = row["社員番号"]
                date = row["日付"]
                work_time = row["作業時間"]
                print(f"[{i}件目] 社員番号={employee_id} 日付={date} 作業時間={work_time}")

                # 日報入力ボタンを押す
                for btn in page.query_selector_all("button"):
                    if "日報入力" in page.evaluate("el => el.textContent", btn):
                        btn.click()
                        break
                page.wait_for_load_state("networkidle")

                # 入力
                page.fill("#uid", employee_id)
                page.fill("#jdate", date)
                page.fill("#jtime", work_time)

                # 登録ボタンを押す
                page.click('input[type="submit"]')
                page.wait_for_load_state("networkidle")
                print(f"  -> 登録完了")

                # システムメニューボタンを押す（次の件へ戻る）
                page.click("#btn_001")
                page.wait_for_load_state("networkidle")

        print("全件入力完了しました")

        # コンテキストを閉じると録画が保存される
        context.close()
        browser.close()

        # 保存されたビデオファイルのパスを表示
        import os
        videos = [f for f in os.listdir(VIDEO_DIR) if f.endswith(".webm")]
        for v in videos:
            print(f"録画保存: {VIDEO_DIR}\\{v}")


if __name__ == "__main__":
    run()
