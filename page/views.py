import json
from pathlib import Path

from django.contrib import messages
from django.db.models import Case, IntegerField, Q, Value, When
from django.shortcuts import get_object_or_404, redirect, render
from django.templatetags.static import static
from django.urls import reverse
from django.views.decorators.http import require_POST

from .models import Article, GalleryItem, Order, Product, SiteProfile

BASE_DIR = Path(__file__).resolve().parent.parent  # greenhouse_site/
CONTENT_FILE = BASE_DIR / "content.json"

DEFAULT_CONTENT = {
    "profile": {
        "username": "greenhouse.esf",
        "full_name": "گلخانه",
        "bio": "",
        "phone": "",
        "phone_display": "",
        "url": "https://www.instagram.com/greenhouse.esf/",
    },
    "logo": "img/logo.png",
    "hero": [],
    "products": [],
}


def _asset_exists(rel: str) -> bool:
    return bool(rel) and (BASE_DIR / "static" / rel).exists()


def _load_json_content():
    content = json.loads(json.dumps(DEFAULT_CONTENT))
    if CONTENT_FILE.exists():
        try:
            content.update(json.loads(CONTENT_FILE.read_text(encoding="utf-8")))
        except Exception:
            pass
    return content


def _item_field(item, *keys, default=""):
    """هم از dict (content.json) هم از مدل دیتابیس مقدار بخوان."""
    for k in keys:
        if isinstance(item, dict):
            v = item.get(k)
        else:
            v = getattr(item, k, None)
        if v:
            return v
    return default


def _build_context(profile_dict, logo, hero_items, product_items):
    profile = dict(profile_dict)
    if not profile.get("phone_display"):
        profile["phone_display"] = profile.get("phone", "")
    try:
        profile["followers_display"] = f"{int(profile.get('followers') or 0):,}"
    except (TypeError, ValueError):
        profile["followers_display"] = ""

    avatar = profile.pop("avatar", "") or ""
    profile["avatar_exists"] = _asset_exists(avatar)
    profile["avatar_url"] = static(avatar) if avatar else ""

    context = {
        "profile": profile,
        "logo": logo,
        "logo_exists": _asset_exists(logo or ""),
        "logo_url": static(logo) if logo else "",
        "hero": [],
        "products": [],
    }

    for item in hero_items:
        img = _item_field(item, "img", "image")
        # لینک مقاله‌ی متناظر با آیتم هیرو (hero-<id>)
        article_url = ""
        item_id = getattr(item, "id", None)
        if item_id and Article.objects.filter(slug=f"hero-{item_id}", active=True).exists():
            article_url = reverse("article_detail", args=[f"hero-{item_id}"])
        context["hero"].append({
            "exists": _asset_exists(img),
            "url_static": static(img) if img else "",
            "caption": _item_field(item, "caption"),
            "ig": _item_field(item, "ig", "ig_url"),
            "article_url": article_url,
        })
    for item in product_items:
        img = _item_field(item, "img", "image")
        context["products"].append({
            "exists": _asset_exists(img),
            "url_static": static(img) if img else "",
            "caption": _item_field(item, "caption"),
            "ig": _item_field(item, "ig", "ig_url"),
        })
    return context


# ================= سبد خرید (session) =================

def _cart_get(request):
    return request.session.get("cart", {})


def _cart_save(request, cart):
    request.session["cart"] = cart
    request.session.modified = True


def _cart_count(cart):
    return sum(int(q) for q in cart.values())


def _cart_lines(cart):
    """تبدیل dict سبد به خطوط با جزئیات محصول."""
    ids = [int(k) for k in cart.keys()]
    prods = {p.id: p for p in Product.objects.filter(id__in=ids)}
    lines = []
    for pid_s, qty in cart.items():
        p = prods.get(int(pid_s))
        if p is None:
            continue
        qty = int(qty)
        lines.append({"product": p, "qty": qty, "subtotal": p.price * qty})
    total = sum(l["subtotal"] for l in lines)
    return lines, total


def _base_context(request):
    """اطلاعات مشترک همه صفحات."""
    cart = _cart_get(request)
    prof = SiteProfile.objects.filter(pk=1).first()
    ctx = {"cart_count": _cart_count(cart)}
    if prof:
        ctx["pay_card"] = prof.card_number
        ctx["pay_holder"] = prof.card_holder
        ctx["pay_sheba"] = prof.sheba
        ctx["topbar"] = {
            "phone": prof.phone,
            "phone_display": prof.phone_display or prof.phone,
            "phone_wa": prof.phone_wa,
            "phone_wa_display": prof.phone_wa_display or prof.phone_wa,
        }
        if prof.logo and _asset_exists(prof.logo):
            ctx["logo_url"] = static(prof.logo)
    else:
        ctx["topbar"] = {}
    return ctx


# ================= صفحه اصلی =================

def home(request):
    ctx = _base_context(request)

    # --- اولویت با دیتابیس (پنل ادمین) ---
    if GalleryItem.objects.exists():
        prof = SiteProfile.get_solo()
        hero_qs = GalleryItem.objects.filter(kind=GalleryItem.KIND_HERO, active=True)
        prod_qs = GalleryItem.objects.filter(kind=GalleryItem.KIND_PRODUCT, active=True)
        context = _build_context(
            {
                "username": prof.username,
                "full_name": prof.full_name,
                "bio": prof.bio,
                "phone": prof.phone,
                "phone_display": prof.phone_display,
                "phone_wa": prof.phone_wa,
                "phone_wa_display": prof.phone_wa_display,
                "url": prof.url,
                "followers": prof.followers,
                "avatar": prof.avatar,
            },
            prof.logo,
            list(hero_qs),
            list(prod_qs),
        )
    else:
        content = _load_json_content()
        context = _build_context(
            content.get("profile", {}), content.get("logo", ""),
            content.get("hero", []), content.get("products", []),
        )

    # بخش‌های جدید: کاتالوگ محصولات + مقالات (مقاله‌های هیرو در فهرست مقالات نمی‌آیند)
    context["shop_products"] = list(Product.objects.all()[:12])
    context["articles"] = list(
        Article.objects.filter(active=True).exclude(slug__startswith="hero-")[:6]
    )
    context.update(ctx)
    context["topbar"] = context.get("topbar") or {
        "phone": context["profile"].get("phone", ""),
        "phone_display": context["profile"].get("phone_display", ""),
        "phone_wa": context["profile"].get("phone_wa", ""),
        "phone_wa_display": context["profile"].get("phone_wa_display", ""),
    }
    return render(request, "index.html", context)


# ================= صفحات محصول =================

def product_detail(request, slug):
    product = get_object_or_404(Product, slug=slug)
    related = list(Product.objects.filter(
        is_available=True).exclude(id=product.id)[:4])
    context = _base_context(request)
    context.update({"product": product, "related": related})
    return render(request, "product_detail.html", context)


# ================= صفحات مقاله =================

def _body_blocks(body):
    """تبدیل متن مقاله به بلوک‌های h2/پاراگراف («##» = تیتر)."""
    import re
    blocks = []
    for chunk in re.split(r"\n\s*\n", body or ""):
        chunk = chunk.strip()
        if not chunk:
            continue
        if chunk.startswith("## "):
            blocks.append({"h2": True, "text": chunk[3:].strip()})
        else:
            blocks.append({"h2": False, "text": chunk})
    return blocks


def article_detail(request, slug):
    article = get_object_or_404(Article, slug=slug, active=True)
    # اول مقاله‌های اصلی، بعد مقاله‌های هیرو
    others = list(
        Article.objects.filter(active=True)
        .exclude(id=article.id)
        .order_by(
            Case(When(slug__startswith="hero-", then=Value(1)), default=Value(0),
                 output_field=IntegerField()),
            "-published_at",
        )[:3]
    )
    # تصویر اصلی هیرو (عکس کامل، نه کاور بریده‌شده) برای نمایش در صفحه مقاله
    hero_image = ""
    hero_id = None
    if article.slug.startswith("hero-"):
        try:
            hero_id = int(article.slug.split("-")[1])
        except (IndexError, ValueError):
            hero_id = None
        if hero_id:
            item = GalleryItem.objects.filter(id=hero_id, kind="hero").first()
            if item:
                img = _item_field(item, "img", "image")
                if img and _asset_exists(img):
                    hero_image = static(img)

    context = _base_context(request)
    context.update({
        "article": article,
        "others": others,
        "body_blocks": _body_blocks(article.body),
        "hero_image": hero_image,
    })
    return render(request, "article_detail.html", context)


# ================= سبد خرید =================

@require_POST
def cart_add(request, product_id):
    product = get_object_or_404(Product, id=product_id)
    if not product.is_available:
        messages.error(request, "این محصول ناموجود است.")
        return redirect("home")
    try:
        qty = max(1, int(request.POST.get("qty", 1)))
    except ValueError:
        qty = 1
    cart = _cart_get(request)
    key = str(product.id)
    cart[key] = int(cart.get(key, 0)) + qty
    _cart_save(request, cart)
    messages.success(request, f"«{product.name}» به سبد خرید اضافه شد.")
    nxt = request.POST.get("next") or "cart_view"
    return redirect(nxt)


@require_POST
def cart_remove(request, product_id):
    cart = _cart_get(request)
    cart.pop(str(product_id), None)
    _cart_save(request, cart)
    return redirect("cart_view")


@require_POST
def cart_set_qty(request, product_id):
    cart = _cart_get(request)
    key = str(product_id)
    if key in cart:
        try:
            qty = int(request.POST.get("qty", 1))
        except ValueError:
            qty = 1
        if qty <= 0:
            cart.pop(key, None)
        else:
            cart[key] = qty
        _cart_save(request, cart)
    return redirect("cart_view")


def cart_view(request):
    cart = _cart_get(request)
    lines, total = _cart_lines(cart)
    context = _base_context(request)
    context.update({"lines": lines, "total": total})
    return render(request, "cart.html", context)


# ================= تسویه حساب (کارت به کارت + مشخصات ارسال) =================

def checkout(request):
    cart = _cart_get(request)
    lines, total = _cart_lines(cart)
    if not lines:
        return redirect("cart_view")

    context = _base_context(request)
    context.update({"lines": lines, "total": total, "form": {}})

    if request.method == "POST":
        form = {
            "full_name": (request.POST.get("full_name") or "").strip(),
            "phone": (request.POST.get("phone") or "").strip(),
            "address": (request.POST.get("address") or "").strip(),
            "postal_code": (request.POST.get("postal_code") or "").strip(),
            "note": (request.POST.get("note") or "").strip(),
            "transaction_code": (request.POST.get("transaction_code") or "").strip(),
        }
        errors = []
        if len(form["full_name"]) < 3:
            errors.append("نام و نام خانوادگی را کامل وارد کنید.")
        if not form["phone"].isdigit() or not (form["phone"].startswith("09") and
                                               len(form["phone"]) == 11):
            errors.append("شماره موبایل معتبر (۰۹…) وارد کنید.")
        if len(form["address"]) < 10:
            errors.append("آدرس کامل پستی لازم است (خیابان، پلاک، شهر).")
        if not form["postal_code"].isdigit() or len(form["postal_code"]) not in (10,):
            errors.append("کد پستی ۱۰ رقمی وارد کنید.")

        if errors:
            context["form"] = form
            context["errors"] = errors
            return render(request, "checkout.html", context)

        order = Order.objects.create(
            full_name=form["full_name"],
            phone=form["phone"],
            address=form["address"],
            postal_code=form["postal_code"],
            note=form["note"],
            transaction_code=form["transaction_code"],
            items=[{
                "id": l["product"].id,
                "name": l["product"].name,
                "price": l["product"].price,
                "qty": l["qty"],
            } for l in lines],
            total=total,
        )
        # خالی کردن سبد
        request.session["cart"] = {}
        request.session.modified = True
        return redirect("order_success", pk=order.pk)

    return render(request, "checkout.html", context)


def order_success(request, pk):
    order = get_object_or_404(Order, pk=pk)
    context = _base_context(request)
    context.update({"order": order})
    return render(request, "order_success.html", context)
