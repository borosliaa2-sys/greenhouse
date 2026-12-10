from django.contrib import admin
from django.utils.html import format_html
from django.utils.translation import gettext_lazy as _

from .models import Article, GalleryItem, Order, Product, SiteProfile


@admin.register(SiteProfile)
class SiteProfileAdmin(admin.ModelAdmin):
    list_display = ("full_name", "username", "phone_display", "phone_wa_display",
                    "followers", "updated_at")
    fieldsets = (
        (_("هویت صفحه"), {"fields": ("username", "full_name", "bio", "url", "followers")}),
        (_("شماره‌های تماس (هدر سایت)"), {"fields": (
            ("phone", "phone_display"), ("phone_wa", "phone_wa_display"))}),
        (_("تصاویر"), {"fields": ("logo", "avatar")}),
        (_("پرداخت کارت به کارت"), {"fields": (
            ("card_number", "card_holder"), "sheba")}),
    )

    def has_add_permission(self, request):
        # تک‌ردیف
        return not SiteProfile.objects.exists()

    def has_delete_permission(self, request, obj=None):
        return False


class GalleryItemAdmin(admin.ModelAdmin):
    list_display = ("preview", "kind", "short_caption", "order", "active", "ig_link")
    list_editable = ("order", "active")
    list_filter = ("kind", "active")
    search_fields = ("caption", "ig_url", "image")
    ordering = ("kind", "order")
    fields = ("kind", "image", "caption", "ig_url", "order", "active")
    actions = ["activate", "deactivate"]

    @admin.display(description=_("پیش‌نمایش"))
    def preview(self, obj):
        if obj.image:
            return format_html(
                '<img src="/static/{}" style="height:38px;border-radius:6px">', obj.image)
        return "—"

    @admin.display(description=_("کپشن"))
    def short_caption(self, obj):
        return (obj.caption or "").replace("\n", " ")[:55] or "—"

    @admin.display(description=_("لینک"))
    def ig_link(self, obj):
        if obj.ig_url:
            return format_html('<a href="{}" target="_blank">مشاهده ↗</a>', obj.ig_url)
        return "—"

    @admin.action(description=_("فعال کردن"))
    def activate(self, request, queryset):
        queryset.update(active=True)

    @admin.action(description=_("غیرفعال کردن (مخفی از سایت)"))
    def deactivate(self, request, queryset):
        queryset.update(active=False)


@admin.register(GalleryItem)
class HeroItemAdmin(GalleryItemAdmin):
    pass


@admin.register(Product)
class ProductAdmin(admin.ModelAdmin):
    list_display = ("preview", "name", "price", "is_available",
                    "slug", "created_at")
    list_editable = ("price", "is_available")
    list_filter = ("is_available",)
    search_fields = ("name", "slug", "description")
    prepopulated_fields = {"slug": ("name",)}
    fields = ("name", "slug", "price", "is_available",
              "short_desc", "description", "image")

    @admin.display(description=_("تصویر"))
    def preview(self, obj):
        if obj.image:
            return format_html('<img src="/static/{}" style="height:38px;border-radius:6px">',
                               obj.image)
        return "—"


@admin.register(Article)
class ArticleAdmin(admin.ModelAdmin):
    list_display = ("title", "active", "published_at", "short_meta")
    list_editable = ("active",)
    search_fields = ("title", "meta_description", "body")
    prepopulated_fields = {"slug": ("title",)}
    fields = ("title", "slug", "meta_description", "image", "body",
              "active", "published_at")
    readonly_fields = ("published_at",)

    @admin.display(description=_("متا"))
    def short_meta(self, obj):
        return (obj.meta_description or "")[:60]


@admin.register(Order)
class OrderAdmin(admin.ModelAdmin):
    list_display = ("id", "full_name", "phone", "total", "status",
                    "transaction_code", "created_at")
    list_editable = ("status",)
    list_filter = ("status", "created_at")
    search_fields = ("full_name", "phone", "address", "transaction_code")
    readonly_fields = ("items", "total", "created_at")
    fieldsets = (
        (_("مشخصات ارسال"), {"fields": (
            "full_name", "phone", "address", "postal_code", "note")}),
        (_("پرداخت"), {"fields": ("transaction_code", "status")}),
        (_("اقلام (خودکار)"), {"fields": ("items", "total", "created_at")}),
    )
