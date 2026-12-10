#!/usr/bin/env bash
# اسکریپت build روی Render — بهینه برای پلن رایگان
set -o errexit

echo "▶ نصب پکیج‌ها"
pip install --no-cache-dir -r requirements.txt

echo "▶ جمع‌آوری استاتیک"
# اگر Cloudinary ست است، WhiteNoise لازم نیست
python manage.py collectstatic --no-input

echo "▶ مهاجرت دیتابیس"
python manage.py migrate --no-input --fake-initial

echo "▶ داده‌های اولیه (فقط اگر خالی باشد)"
python manage.py sync_content --no-input || true

echo "▶ سوپر یوزر از متغیرهای محیطی"
python manage.py ensure_superuser --no-input || true

echo "✔ build تمام شد"
