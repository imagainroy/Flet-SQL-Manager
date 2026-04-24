from database.db import get_session
from database.models import Sale, SaleItem, Product


class SaleService:
    @staticmethod
    def list_all():
        with get_session() as s:
            sales = s.query(Sale).order_by(Sale.id.asc()).all()
            for sale in sales:
                _ = sale.items
                for it in sale.items:
                    _ = it.product.name if it.product else None
            return sales

    @staticmethod
    def get(sale_id: int):
        with get_session() as s:
            sale = s.get(Sale, sale_id)
            if sale:
                _ = [(it.product.name if it.product else "?") for it in sale.items]
            return sale

    @staticmethod
    def binary_search(target_id: int):
        """Binary search across sales sorted by ID."""
        sales = SaleService.list_all()
        lo, hi = 0, len(sales) - 1
        while lo <= hi:
            mid = (lo + hi) // 2
            if sales[mid].id == target_id:
                return sales[mid]
            elif sales[mid].id < target_id:
                lo = mid + 1
            else:
                hi = mid - 1
        return None

    @staticmethod
    def create(customer_name, contact_number, address, items):
        """
        items: list of dicts {product_id, quantity}
        Auto-deducts inventory.
        """
        with get_session() as s:
            sale = Sale(
                customer_name=customer_name.strip(),
                contact_number=contact_number.strip(),
                address=address.strip(),
                total=0.0,
            )
            s.add(sale)
            s.flush()

            total = 0.0
            for entry in items:
                product = s.get(Product, int(entry["product_id"]))
                if not product:
                    raise ValueError(f"Product {entry['product_id']} not found")
                qty = int(entry["quantity"])
                if qty <= 0:
                    raise ValueError("Quantity must be greater than zero")
                if product.quantity < qty:
                    raise ValueError(f"Not enough stock for '{product.name}' (have {product.quantity})")
                subtotal = product.price * qty
                total += subtotal
                product.quantity -= qty
                s.add(SaleItem(
                    sale_id=sale.id,
                    product_id=product.id,
                    quantity=qty,
                    unit_price=product.price,
                    subtotal=subtotal,
                ))

            sale.total = total
            s.commit()
            s.refresh(sale)
            return sale.id

    @staticmethod
    def delete(sale_id: int):
        """Delete a sale and restore inventory."""
        with get_session() as s:
            sale = s.get(Sale, sale_id)
            if not sale:
                return False
            for it in sale.items:
                product = s.get(Product, it.product_id)
                if product:
                    product.quantity += it.quantity
            s.delete(sale)
            s.commit()
            return True
