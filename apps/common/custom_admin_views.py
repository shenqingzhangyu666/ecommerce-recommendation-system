import json
from decimal import Decimal, InvalidOperation
from functools import wraps

from django.conf import settings
from django.contrib.auth.decorators import login_required
from django.http import HttpResponseForbidden, JsonResponse
from django.shortcuts import get_object_or_404, redirect, render
from django.views.decorators.csrf import csrf_exempt
from django.views.decorators.http import require_http_methods

from apps.products.models import Product
from apps.recommendation.models import UserBehaviorLog


def _admin_required(view_func):
    @wraps(view_func)
    def _wrapped(request, *args, **kwargs):
        if not request.user.is_authenticated:
            return redirect(settings.LOGIN_URL)
        if not (request.user.is_staff or request.user.is_superuser):
            return HttpResponseForbidden("403 Forbidden: admin permission required.")
        return view_func(request, *args, **kwargs)

    return _wrapped


def _admin_api_required(view_func):
    @wraps(view_func)
    def _wrapped(request, *args, **kwargs):
        if not request.user.is_authenticated:
            return JsonResponse({"ok": False, "error": "not_authenticated"}, status=401)
        if not (request.user.is_staff or request.user.is_superuser):
            return JsonResponse({"ok": False, "error": "permission_denied"}, status=403)
        return view_func(request, *args, **kwargs)

    return _wrapped


def _json_body(request):
    if not request.body:
        return {}
    try:
        return json.loads(request.body.decode("utf-8"))
    except (json.JSONDecodeError, UnicodeDecodeError):
        return {}


@_admin_required
def admin_dashboard(request):
    return render(request, "admin/dashboard_custom.html")


@_admin_api_required
@csrf_exempt
@require_http_methods(["GET", "POST"])
def api_admin_products(request):
    if request.method == "GET":
        products = Product.objects.select_related("category").all().order_by("-id")
        data = [
            {
                "id": p.id,
                "name": p.name,
                "description": p.description or "",
                "price": str(p.price),
                "stock": p.stock,
                "category": p.category.name if p.category else "",
                "view_count": p.view_count,
                "favorite_count": p.favorite_count,
                "created_at": p.created_at.strftime("%Y-%m-%d %H:%M:%S"),
            }
            for p in products
        ]
        return JsonResponse({"ok": True, "items": data})

    payload = _json_body(request)
    name = (payload.get("name") or "").strip()
    if not name:
        return JsonResponse({"ok": False, "error": "name is required"}, status=400)

    raw_price = payload.get("price", "0")
    try:
        price = Decimal(str(raw_price))
    except (InvalidOperation, TypeError, ValueError):
        return JsonResponse({"ok": False, "error": "price is invalid"}, status=400)

    raw_stock = payload.get("stock", 0)
    try:
        stock = int(raw_stock)
    except (TypeError, ValueError):
        return JsonResponse({"ok": False, "error": "stock is invalid"}, status=400)

    product = Product.objects.create(
        name=name,
        description=(payload.get("description") or "").strip(),
        price=price,
        stock=max(stock, 0),
    )
    return JsonResponse(
        {
            "ok": True,
            "item": {
                "id": product.id,
                "name": product.name,
                "description": product.description or "",
                "price": str(product.price),
                "stock": product.stock,
            },
        },
        status=201,
    )


@_admin_api_required
@require_http_methods(["GET"])
def api_admin_behaviors(request):
    logs = (
        UserBehaviorLog.objects.select_related("user", "product")
        .all()
        .order_by("-id")
    )
    data = [
        {
            "id": item.id,
            "user_id": item.user_id,
            "username": item.user.username if item.user else "",
            "product_id": item.product_id,
            "product_name": item.product.name if item.product else "",
            "behavior_type": item.behavior_type,
            "session_id": item.session_id or "",
            "created_at": item.created_at.strftime("%Y-%m-%d %H:%M:%S"),
        }
        for item in logs
    ]
    return JsonResponse({"ok": True, "items": data})


@_admin_api_required
@csrf_exempt
@_admin_api_required
@require_http_methods(["PUT", "DELETE"])
def api_admin_product_detail(request, product_id: int):
    product = get_object_or_404(Product, pk=product_id)
    if request.method == "DELETE":
        product.delete()
        return JsonResponse({"ok": True})

    payload = _json_body(request)
    if "name" in payload:
        name = (payload.get("name") or "").strip()
        if not name:
            return JsonResponse({"ok": False, "error": "name is required"}, status=400)
        product.name = name

    if "description" in payload:
        product.description = (payload.get("description") or "").strip()

    if "price" in payload:
        try:
            product.price = Decimal(str(payload.get("price")))
        except (InvalidOperation, TypeError, ValueError):
            return JsonResponse({"ok": False, "error": "price is invalid"}, status=400)

    if "stock" in payload:
        try:
            stock = int(payload.get("stock"))
        except (TypeError, ValueError):
            return JsonResponse({"ok": False, "error": "stock is invalid"}, status=400)
        product.stock = max(stock, 0)

    product.save()
    return JsonResponse(
        {
            "ok": True,
            "item": {
                "id": product.id,
                "name": product.name,
                "description": product.description or "",
                "price": str(product.price),
                "stock": product.stock,
            },
        }
    )

