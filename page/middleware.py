class NoCacheHTMLMiddleware:
    """صفحات HTML کش نشوند؛ healthz سبک بماند و دیتابیس لمس نشود."""

    SKIP_PREFIXES = ("/static/", "/media/")

    def __init__(self, get_response):
        self.get_response = get_response

    def __call__(self, request):
        # مسیرهای استاتیک و healthz را بدون دستکاری رد کن (کمترین سربار)
        if request.path.startswith(self.SKIP_PREFIXES) or request.path.startswith("/healthz"):
            return self.get_response(request)
        response = self.get_response(request)
        if "text/html" in response.get("Content-Type", ""):
            response["Cache-Control"] = "no-store, no-cache, must-revalidate, max-age=0"
        return response
