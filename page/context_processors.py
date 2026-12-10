import os
import time


def static_version(request):
    """نسخه‌ی کش‌شکن برای فایل‌های استاتیک: با هر تغییر فایل، عدد عوض می‌شود."""
    try:
        css = os.path.join(os.path.dirname(os.path.dirname(__file__)), "static", "css", "style.css")
        ver = str(int(os.path.getmtime(css)))
    except OSError:
        ver = str(int(time.time()))
    return {"STATIC_VER": ver}
