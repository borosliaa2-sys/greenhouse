from pathlib import Path

from django.core.management.base import BaseCommand
from django.db import transaction

from page.models import GalleryItem, SiteProfile

CONTENT_FILE = Path(__file__).resolve().parent.parent.parent.parent / "content.json"


class Command(BaseCommand):
    help = "همگام‌سازی content.json با دیتابیس پنل ادمین (افزودن/به‌روزرسانی؛ حذف‌ها حفظ می‌شوند)"

    def handle(self, *args, **options):
        import json

        if not CONTENT_FILE.exists():
            self.stderr.write(f"پیدا نشد: {CONTENT_FILE}")
            return

        data = json.loads(CONTENT_FILE.read_text(encoding="utf-8"))

        with transaction.atomic():
            # --- پروفایل ---
            p = data.get("profile", {})
            prof = SiteProfile.get_solo()
            prof.username = p.get("username", prof.username)
            prof.full_name = p.get("full_name", "") or prof.full_name
            prof.bio = p.get("bio", "") or prof.bio
            prof.phone = p.get("phone", "") or prof.phone
            prof.phone_display = p.get("phone_display", "") or prof.phone_display
            prof.phone_wa = p.get("phone_wa", "") or prof.phone_wa
            prof.phone_wa_display = p.get("phone_wa_display", "") or prof.phone_wa_display
            prof.url = p.get("url", "") or prof.url
            if p.get("followers") is not None:
                prof.followers = p["followers"]
            prof.logo = data.get("logo", prof.logo)
            prof.avatar = data.get("avatar", "") or prof.avatar
            prof.save()
            self.stdout.write("  پروفایل به‌روزرسانی شد ✔")

            # --- گالری ---
            created = updated = 0
            for kind, key in (("hero", "hero"), ("product", "products")):
                for i, item in enumerate(data.get(key, []), 1):
                    ig = item.get("ig", "")
                    img = item.get("img", "")
                    caption = item.get("caption", "")
                    if not ig and not img:
                        continue
                    obj = None
                    if ig:
                        obj = GalleryItem.objects.filter(kind=kind, ig_url=ig).first()
                    if obj is None and img:
                        obj = GalleryItem.objects.filter(kind=kind, image=img).first()
                    if obj:
                        changed = False
                        for attr, val in (("image", img), ("caption", caption),
                                          ("ig_url", ig), ("order", i)):
                            if val and getattr(obj, attr) != val:
                                setattr(obj, attr, val)
                                changed = True
                        if changed:
                            obj.save()
                            updated += 1
                    else:
                        GalleryItem.objects.create(
                            kind=kind, image=img, caption=caption,
                            ig_url=ig, order=i, active=True)
                        created += 1

            total_hero = GalleryItem.objects.filter(kind="hero").count()
            total_prod = GalleryItem.objects.filter(kind="product").count()
            self.stdout.write(
                f"  گالری: {created} جدید، {updated} به‌روزرسانی "
                f"| هیرو={total_hero} محصول={total_prod} ✔")

        self.stdout.write(self.style.SUCCESS("همگام‌سازی کامل شد ✔"))
