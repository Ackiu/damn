from decimal import Decimal
from .models import Product, CartItem

SESSION_KEY = 'cart'


class Cart:
    """Зочин → session, нэвтэрсэн хэрэглэгч → өгөгдлийн сан (сервер)."""

    def __init__(self, request):
        self.session = request.session
        self.user = request.user if request.user.is_authenticated else None

    # ---- дотоод туслахууд ----
    def _quantities(self):
        if self.user:
            return {str(i.product_id): i.quantity for i in CartItem.objects.filter(user=self.user)}
        return self.session.get(SESSION_KEY, {})

    def _set_qty(self, key, qty):
        if self.user:
            if qty <= 0:
                CartItem.objects.filter(user=self.user, product_id=key).delete()
            else:
                CartItem.objects.update_or_create(
                    user=self.user, product_id=key, defaults={'quantity': min(qty, 99)})
        else:
            data = self.session.setdefault(SESSION_KEY, {})
            if qty <= 0:
                data.pop(key, None)
            else:
                data[key] = min(qty, 99)
            self.session.modified = True

    # ---- нийтийн API ----
    def add(self, product_id, qty=1):
        key = str(product_id)
        self._set_qty(key, self._quantities().get(key, 0) + qty)

    def set(self, product_id, qty):
        self._set_qty(str(product_id), qty)

    def remove(self, product_id):
        self._set_qty(str(product_id), 0)

    def clear(self):
        if self.user:
            CartItem.objects.filter(user=self.user).delete()
        else:
            self.session[SESSION_KEY] = {}
            self.session.modified = True

    def __len__(self):
        return sum(self._quantities().values())

    def items(self):
        qtys = self._quantities()
        rows = []
        for p in Product.objects.filter(pk__in=[int(k) for k in qtys]):
            qty = qtys[str(p.pk)]
            unit = p.sale_price if p.is_sale else p.price
            rows.append({'product': p, 'qty': qty, 'unit': unit, 'total': unit * qty})
        return rows

    def total(self):
        return sum((r['total'] for r in self.items()), Decimal('0'))


def merge_session_cart(user, session):
    """Нэвтрэхэд зочин байхдаа нэмсэн барааг өгөгдлийн сан руу нэгтгэнэ."""
    data = session.get(SESSION_KEY) or {}
    for key, qty in data.items():
        item, created = CartItem.objects.get_or_create(
            user=user, product_id=int(key), defaults={'quantity': min(qty, 99)})
        if not created:
            item.quantity = min(item.quantity + qty, 99)
            item.save()
    session[SESSION_KEY] = {}
    session.modified = True
