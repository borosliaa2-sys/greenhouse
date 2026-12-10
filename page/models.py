from django.db import models
from django.utils.translation import gettext_lazy as _


class SiteProfile(models.Model):
    """اطلاعات صفحه: بیو، شماره‌ها، لوگو، آواتار (تک‌ردیف)."""

    username = models.CharField(_("شناسه اینستاگرام"), max_length=100, default="greenhouse.esf")
    full_name = models.CharField(_("نام"), max_length=200, blank=True)
    bio = models.TextField(_("بیوگرافی"), blank=True)
    phone = models.CharField(_("شماره تماس"), max_length=20, blank=True)
    phone_display = models.CharField(_("نمایش شماره تماس"), max_length=30, blank=True)
    phone_wa = models.CharField(_("شماره واتس‌اپ"), max_length=20, blank=True)
    phone_wa_display = models.CharField(_("نمایش واتس‌اپ"), max_length=30, blank=True)
    url = models.URLField(_("آدرس اینستاگرام"), blank=True)
    followers = models.BigIntegerField(_("تعداد فالوور"), null=True, blank=True)
    logo = models.CharField(_("مسیر لوگو (static)"), max_length=200, blank=True)
    avatar = models.CharField(_("مسیر آواتار (static)"), max_length=200, blank=True)
    # اطلاعات پرداخت کارت به کارت
    card_number = models.CharField(_("شماره کارت"), max_length=30, blank=True,
                                   default="6037991234567890")
    card_holder = models.CharField(_("صاحب کارت"), max_length=100, blank=True,
                                   default="نام صاحب کارت")
    sheba = models.CharField(_("شماره شبا"), max_length=40, blank=True,
                             default="IR00 0000 0000 0000 0000 0000 01")
    updated_at = models.DateTimeField(_("آخرین بروزرسانی"), auto_now=True)

    class Meta:
        verbose_name = _("پروفایل سایت")
        verbose_name_plural = _("پروفایل سایت")

    def __str__(self):
        return self.full_name or self.username

    def save(self, *args, **kwargs):
        # همیشه فقط یک ردیف
        self.pk = 1
        super().save(*args, **kwargs)

    @classmethod
    def get_solo(cls):
        obj, _ = cls.objects.get_or_create(pk=1)
        return obj


class GalleryItem(models.Model):
    """آیتم‌های گالری: بنر هیرو یا محصول."""

    KIND_HERO = "hero"
    KIND_PRODUCT = "product"
    KINDS = [
        (KIND_HERO, _("بنر هیرو")),
        (KIND_PRODUCT, _("محصول")),
    ]

    kind = models.CharField(_("نوع"), max_length=10, choices=KINDS)
    image = models.CharField(_("مسیر تصویر (static)"), max_length=200)
    caption = models.TextField(_("کپشن"), blank=True)
    ig_url = models.URLField(_("لینک پست"), blank=True)
    order = models.PositiveIntegerField(_("ترتیب"), default=0)
    active = models.BooleanField(_("نمایش در سایت"), default=True)
    created_at = models.DateTimeField(_("تاریخ افزودن"), auto_now_add=True)

    class Meta:
        verbose_name = _("آیتم گالری")
        verbose_name_plural = _("آیتم‌های گالری")
        ordering = ["order", "id"]

    def __str__(self):
        label = (self.caption or self.image).replace("\n", " ")
        return f"[{self.get_kind_display()}] {label[:45]}"

    @property
    def title(self):
        for line in (self.caption or "").splitlines():
            line = line.strip()
            if line:
                return line[:70]
        return ""


class Product(models.Model):
    """محصول فروشگاهی (کاتالوگ) با قیمت و موجودی."""

    name = models.CharField(_("نام محصول"), max_length=200)
    slug = models.SlugField(_("اسلاگ (URL)"), max_length=220, unique=True,
                            allow_unicode=True)
    price = models.PositiveIntegerField(_("قیمت (تومان)"))
    is_available = models.BooleanField(_("موجود است"), default=True)
    short_desc = models.CharField(_("توضیح کوتاه"), max_length=300, blank=True)
    description = models.TextField(_("توضیحات کامل"), blank=True)
    image = models.CharField(_("مسیر تصویر (static)"), max_length=200)
    created_at = models.DateTimeField(_("تاریخ ایجاد"), auto_now_add=True)

    class Meta:
        verbose_name = _("محصول")
        verbose_name_plural = _("محصولات فروشگاه")
        ordering = ["-created_at"]

    def __str__(self):
        return self.name

    @property
    def price_display(self):
        return f"{self.price:,}"


class Article(models.Model):
    """مقاله سئو محور."""

    title = models.CharField(_("عنوان"), max_length=250)
    slug = models.SlugField(_("اسلاگ (URL)"), max_length=260, unique=True,
                            allow_unicode=True)
    meta_description = models.CharField(_("توضیح متا (سئو)"), max_length=300)
    body = models.TextField(_("متن مقاله"))
    image = models.CharField(_("مسیر تصویر (static)"), max_length=200, blank=True)
    active = models.BooleanField(_("انتشار"), default=True)
    published_at = models.DateTimeField(_("تاریخ انتشار"), auto_now_add=True)

    class Meta:
        verbose_name = _("مقاله")
        verbose_name_plural = _("مقالات")
        ordering = ["-published_at"]

    def __str__(self):
        return self.title


class Order(models.Model):
    """سفارش با پرداخت کارت به کارت و مشخصات ارسال."""

    STATUS_PENDING = "pending"
    STATUS_PAID = "paid"
    STATUS_SHIPPED = "shipped"
    STATUS_CANCELLED = "cancelled"
    STATUSES = [
        (STATUS_PENDING, _("در انتظار بررسی")),
        (STATUS_PAID, _("پرداخت تأیید شده")),
        (STATUS_SHIPPED, _("ارسال شده")),
        (STATUS_CANCELLED, _("لغو شده")),
    ]

    full_name = models.CharField(_("نام و نام خانوادگی"), max_length=150)
    phone = models.CharField(_("شماره موبایل"), max_length=15)
    address = models.TextField(_("آدرس ارسال"))
    postal_code = models.CharField(_("کد پستی"), max_length=15, blank=True)
    note = models.TextField(_("توضیحات"), blank=True)
    transaction_code = models.CharField(_("کد پیگیری انتقال"), max_length=40, blank=True)
    items = models.JSONField(_("اقلام سفارش"))
    total = models.PositiveIntegerField(_("مبلغ کل (تومان)"))
    status = models.CharField(_("وضعیت"), max_length=15, choices=STATUSES,
                              default=STATUS_PENDING)
    created_at = models.DateTimeField(_("تاریخ ثبت"), auto_now_add=True)

    class Meta:
        verbose_name = _("سفارش")
        verbose_name_plural = _("سفارش‌ها")
        ordering = ["-created_at"]

    def __str__(self):
        return f"سفارش #{self.pk} — {self.full_name} ({self.total:,} تومان)"
