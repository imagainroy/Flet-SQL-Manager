from database.db import get_session
from database.models import Product


class ProductService:
    @staticmethod
    def list_all():
        with get_session() as s:
            return s.query(Product).order_by(Product.id.asc()).all()

    @staticmethod
    def search(query: str):
        """Linear search by name or SKU (case-insensitive)."""
        q = (query or "").strip().lower()
        results = []
        for p in ProductService.list_all():
            if not q or q in p.name.lower() or q in p.sku.lower():
                results.append(p)
        return results

    @staticmethod
    def get(product_id: int):
        with get_session() as s:
            return s.get(Product, product_id)

    @staticmethod
    def create(name, sku, price, quantity, threshold, image_bytes=None):
        with get_session() as s:
            p = Product(
                name=name.strip(),
                sku=sku.strip(),
                price=float(price),
                quantity=int(quantity),
                threshold=int(threshold),
                image=image_bytes,
            )
            s.add(p)
            s.commit()
            s.refresh(p)
            return p

    @staticmethod
    def update(product_id, name, sku, price, quantity, threshold, image_bytes=None, keep_image=True):
        with get_session() as s:
            p = s.get(Product, product_id)
            if not p:
                return None
            p.name = name.strip()
            p.sku = sku.strip()
            p.price = float(price)
            p.quantity = int(quantity)
            p.threshold = int(threshold)
            if image_bytes is not None:
                p.image = image_bytes
            elif not keep_image:
                p.image = None
            s.commit()
            s.refresh(p)
            return p

    @staticmethod
    def delete(product_id):
        with get_session() as s:
            p = s.get(Product, product_id)
            if p:
                s.delete(p)
                s.commit()
                return True
            return False

    @staticmethod
    def low_stock():
        with get_session() as s:
            return s.query(Product).filter(Product.quantity <= Product.threshold).all()
