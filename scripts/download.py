import os
from pathlib import Path
from datetime import datetime

from dotenv import load_dotenv
from playwright.sync_api import sync_playwright


# ==================================
# 1. 读取配置
# ==================================

BASE_DIR = Path(__file__).resolve().parent.parent
print(BASE_DIR)
load_dotenv(BASE_DIR/".env")

USERNAME = os.getenv("PJ_DUAN_USERNAME")
PASSWORD = os.getenv("PJ_DUAN_PASSWORD")
LOGIN_URL = os.getenv("PJ_DUAN_LOGIN_URL")

DOWNLOAD_DIR = BASE_DIR / "downloads"

DOWNLOAD_DIR.mkdir(parents=True, exist_ok=True)


# ==================================
# 2. 检查配置
# ==================================

if not USERNAME or not PASSWORD or not LOGIN_URL:
    raise ValueError("请检查 .env 文件中的账号、密码和登录网址！")


# ==================================
# 3. 自动登录和下载
# ==================================

def download_excel():

    with sync_playwright() as p:

        browser = p.chromium.launch(
            headless=False
        )

        context = browser.new_context(
            accept_downloads=True
        )

        page = context.new_page()

        page.set_default_timeout(30000)

        try:

            print("正在打开公司网站...")

            page.goto(
                LOGIN_URL,
                wait_until="domcontentloaded"
            )

            # --------------------------
            # 登录
            # --------------------------

            print("正在输入账号...")

            page.get_by_role(
                "textbox",
                name="请输入帐号"
            ).fill(USERNAME)

            print("正在输入密码...")

            page.get_by_role(
                "textbox",
                name="请输入密码"
            ).fill(PASSWORD)

            page.get_by_role(
                "textbox",
                name="请输入密码"
            ).press("Enter")

            print("正在等待登录...")

            # 等待登录后的菜单出现
            page.get_by_role(
                "menuitem",
                name="订单下架"
            ).wait_for(timeout=60000)

            print("登录成功！")

            # --------------------------
            # 进入出库列表
            # --------------------------

            print("正在进入订单下架...")

            page.get_by_role(
                "menuitem",
                name="订单下架"
            ).click()

            print("正在进入出库列表...")

            page.get_by_role(
                "menuitem",
                name="出库列表"
            ).click()

            # --------------------------
            # 选择短拣
            # --------------------------

            print("正在选择短拣...")

            page.get_by_text("待下架(23)").click()

            page.get_by_role(
                "checkbox",
                name="Custom selection"
            ).check()

            # --------------------------
            # 导出详情
            # --------------------------

            print("正在导出详情...")

            page.get_by_role(
                "button",
                name="导出详情"
            ).click()

            page.get_by_role(
                "checkbox",
                name="库存分配"
            ).check()

            page.get_by_role(
                "button",
                name="确 定"
            ).click()

            page.get_by_role(
                "button",
                name="确 定"
            ).nth(1).click()

            # --------------------------
            # 进入系统 TMS
            # --------------------------

            print("正在进入系统 TMS...")

            page.get_by_text("系统 TMS").click()

            page.get_by_role(
                "menuitem",
                name="异步导出"
            ).click()

            # --------------------------
            # 下载 Excel
            # --------------------------

            print("正在准备下载...")

            page.get_by_role(
                "button",
                name="下载"
            ).first.click()

            with page.expect_download(timeout=120000) as download_info:

                page.get_by_role(
                    "button",
                    name="确定"
                ).click()

            download = download_info.value

            # 生成带日期时间的文件名
            timestamp = datetime.now().strftime(
                "%Y%m%d_%H%M%S"
            )

            filename = f"company_export_{timestamp}.xlsx"

            save_path = DOWNLOAD_DIR / filename

            download.save_as(save_path)

            print("--------------------------------")
            print("Excel 下载成功！")
            print(f"文件位置：{save_path}")
            print("--------------------------------")

            return save_path

        except Exception as e:

            print("自动化执行失败！")
            print(f"错误信息：{e}")

            # 出错时保存截图，方便排查
            screenshot_path = BASE_DIR / "logs" / "error.png"

            screenshot_path.parent.mkdir(
                parents=True,
                exist_ok=True
            )

            page.screenshot(
                path=str(screenshot_path),
                full_page=True
            )

            print(f"错误截图：{screenshot_path}")

            raise

        finally:

            context.close()
            browser.close()


# ==================================
# 4. 程序入口
# ==================================

if __name__ == "__main__":

    download_excel()
