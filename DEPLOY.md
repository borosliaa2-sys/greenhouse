# راهنمای دیپلوی روی Render (پلن رایگان) + Neon + Cloudinary

## ۱) متغیرهای محیطی که در Render باید ست کنی

در داشبورد Render → سرویس → **Environment** این‌ها را اضافه کن:

| متغیر | مقدار | توضیح |
|---|---|---|
| `DEBUG` | `0` | حالت تولید |
| `SECRET_KEY` | *(خودکار ساخته می‌شود)* | در `render.yaml` با `generateValue` |
| `ALLOWED_HOSTS` | `greenhouse-isfahan.onrender.com` | دامنه‌ی خودت |
| `DATABASE_URL` | `postgresql://user:pass@ep-xxx.neon.tech/db?sslmode=require` | از داشبورد Neon → Connection string |
| `CLOUDINARY_URL` | `cloudinary://API_KEY:API_SECRET@CLOUD_NAME` | از داشبورد Cloudinary |
| `DJANGO_SUPERUSER_USERNAME` | `admin` | **سوپر یوزر خودکار** |
| `DJANGO_SUPERUSER_PASSWORD` | `یک‌رمز-قوی` | |
| `DJANGO_SUPERUSER_EMAIL` | `you@example.com` | |
| `SITE_DOMAIN` | `example.com` | فقط اگر دامنه‌ی اختصاصی داری |

> **سوپر یوزر:** چون به Console دسترسی نداری، `build.sh` هر بار `ensure_superuser` را
> صدا می‌زند و کاربر را از روی env می‌سازد/به‌روز می‌کند. رمز را عوض کنی، در دیپلوی
> بعدی اعمال می‌شود. ساخت مجدد امن است (idempotent).

## ۲) healthz برای بیدار ماندن — بدون مصرف دیتابیس

آدرس: `https://<your-app>.onrender.com/healthz`

- پاسخ ثابت `ok`، **بدون هیچ کوئری به دیتابیس** → مصرف Neon صفر
- `Cache-Control: no-store` → ربات همیشه ۲۰۰ تازه می‌گیرد
- `/readyz` هم هست ولی **آن را به ربات نده** (یک `SELECT 1` می‌زند)

در UptimeRobot: نوع **HTTP(s)**، آدرس `.../healthz`، فاصله **۵ دقیقه**.

## ۳) بهینه‌سازی مصرف ۱۰۰ ساعت

`render.yaml` این‌ها را ست کرده:
- `workers 1 --threads 4` (کمترین سهم CPU)
- `--max-requests 300 --max-requests-jitter 50` → ری‌استارت دوره‌ای، جلوگیری از نشتی حافظه
- `DB_CONN_MAX_AGE=0` → هر درخواست اتصال کوتاه؛ Neon کامپیوت خواب می‌رود
- `SESSION_SAVE_EVERY_REQUEST=False` و `SESSION_COOKIE_AGE=1 هفته` → کمتر نوشتن در DB
- WhiteNoise با `max-age=1 سال` → استاتیک بدون لمس پایتون سرو می‌شود
- **با Cloudinary** استاتیک کامل از CDN می‌آید → پهنای باند Render صفر

## ۴) امنیت‌هایی که اعمال شده

- `ALLOWED_HOSTS` بسته (نه `*`) → هاست ناشناس خطای ۴۰۰ می‌گیرد
- `SECURE_SSL_REDIRECT=1`, `HSTS 1 سال`, `includeSubDomains`, `preload`
- `SECURE_CONTENT_TYPE_NOSNIFF`, `REFERRER_POLICY=same-origin`, `X_FRAME_OPTIONS=SAMEORIGIN`
- کوکی سشن `HttpOnly` + `Secure` + `SameSite=Lax` در تولید
- `SESSION_COOKIE_NAME` تغییر یافته (کاهش اثر حملات حدسی)
- اعتبارسنجی فرم‌ها سمت سرور (نام، موبایل ۱۱ رقمی، کد پستی ۱۰ رقمی)
- سقف آپلود ۵MB

## ۵) ترتیب دیپلوی

1. Neon بساز → `DATABASE_URL` را کپی کن
2. Cloudinary بساز → `CLOUDINARY_URL` را کپی کن
3. در Render: **New → Blueprint** و ریپوی حاوی `render.yaml`
4. متغیرهای `sync: false` را پر کن
5. دیپلوی → `build.sh` خودش migrate + sync_content + superuser را انجام می‌دهد

## ۶) نکته‌ی مهم درباره‌ی پلن رایگان

Render رایگان **دیسک پایدار ندارد**. پس بدون Neon هر دیپلوی دیتابیس را صفر می‌کند.
با `DATABASE_URL` (Neon) داده‌ها پایدار می‌مانند. اگر Cloudinary نگذاری، استاتیک
از خود Render سرو می‌شود (کار می‌کند ولی از سهم پهنای باند کم می‌کند).
