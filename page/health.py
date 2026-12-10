"""
healthz: بررسی سلامت سایت بدون مصرف دیتابیس/کامپیوت اضافه.

هدف: Render کارِ uptime-robot را بپذیرد ولی سرویس بیدار نشود و DB درگیر نشود.
- هیچ کوئری به دیتابیس نمی‌زند (فقط یک پاسخ ثابت).
- میان‌افزار NoCacheHTML آن را کش نمی‌کند → پاسخ همیشه تازه.
- Header مخصوص می‌دهد تا ربات‌ها صف نزنند.
"""
from django.http import HttpResponse
from django.views.decorators.cache import never_cache
from django.views.decorators.http import require_GET


@require_GET
@never_cache
def healthz(request):
    resp = HttpResponse("ok", content_type="text/plain; charset=utf-8")
    resp["Cache-Control"] = "no-store, max-age=0"
    return resp


@require_GET
@never_cache
def readyz(request):
    """مثل healthz اما اتصال دیتابیس را هم یک‌بار چک می‌کند (برای دیباگ دستی)."""
    from django.db import connection
    try:
        with connection.cursor() as c:
            c.execute("SELECT 1")
        body, code = "ok", 200
    except Exception as exc:  # noqa: BLE001
        body, code = f"db-error: {exc.__class__.__name__}", 503
    resp = HttpResponse(body, content_type="text/plain; charset=utf-8", status=code)
    resp["Cache-Control"] = "no-store, max-age=0"
    return resp
