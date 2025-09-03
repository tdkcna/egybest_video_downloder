from playwright.sync_api import sync_playwright
import subprocess
import time

page_url = input("Paste the video page URL: ")

video_data = {"url": None, "headers": {}}

brave_path = r"C:\Program Files\BraveSoftware\Brave-Browser\Application\brave.exe"

with sync_playwright() as p:
    browser = p.chromium.launch(headless=False, executable_path=brave_path)
    context = browser.new_context()
    page = context.new_page()

    # Intercept requests to capture video URL and all headers
    def handle_request(request):
        url = request.url
        if "s1.egybestvid.com" in url and "master.m3u8" in url:
            video_data["url"] = url
            video_data["headers"] = request.headers

    page.on("request", handle_request)
    page.goto(page_url)

    # Wait for the video element to appear and network requests to fire
    try:
        page.wait_for_selector("video.jw-video", timeout=15000)
        page.eval_on_selector("video.jw-video", "video => video.play()")
    except Exception:
        print("❌ Video element not found or cannot play automatically.")

    # Wait a little to allow network requests to fire
    timeout = time.time() + 25
    while video_data["url"] is None and time.time() < timeout:
        time.sleep(0.2)

    # Save cookies
    cookies = context.cookies()
    with open("cookies.txt", "w", encoding="utf-8") as f:
        f.write("# Netscape HTTP Cookie File\n")
        for i, c in enumerate(cookies):
            if i == 0:
                f.write(f"{c['domain']}\tTRUE\t{c['path']}\t{str(c['secure']).upper()}\t0\t{c['name']}\t{c['value']}\n")
            else:
                f.write(f"{c['domain']}\tTRUE\t{c['path']}\t{str(c['secure']).upper()}\t0\t{c['name']}\t{c['value']}\n")

    # Save all headers from intercepted request
    if video_data["headers"]:
        with open("headers.txt", "w", encoding="utf-8") as f:
            for k, v in video_data["headers"].items():
                f.write(f"{k}: {v}\n")

    browser.close()

if video_data["url"]:
    print("✅ Found video URL:", video_data["url"])

    # Build yt-dlp command with all captured headers
    import subprocess

    cmd = ["yt-dlp", video_data["url"], "--cookies", "cookies.txt", "-o", "video.mp4"]

    # Read headers from file and append each as a separate --add-header argument
    with open("headers.txt", "r", encoding="utf-8") as f:
        for line in f:
            line = line.strip()
            if line:  # skip empty lines
                cmd.extend(["--add-header", line])

    print("Downloading video...")
    subprocess.run(cmd)  # for debugging, prints list of args


else:
    print("❌ Could not find the video URL.")
