from playwright.sync_api import sync_playwright
with sync_playwright() as p:
	brower = p.chromium.launch(headless=False)
	page=brower.new_page()
	page.goto("https://www.baidu.com")
	print("browser launched successfully")
	print("current webpage:", page.title())

	input("press enter to close the browser")
	brower.close()
