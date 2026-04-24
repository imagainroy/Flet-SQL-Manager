import flet as ft
from services.sale_service import SaleService
from services.product_service import ProductService
from ui import theme as T


class SalesView:
    def __init__(self, page: ft.Page, on_change=None):
        self.page = page
        self.on_change = on_change
        self.search_id = ""
        self._cart = []  # list of dicts: {product_id, name, price, quantity, max}

        self.search_field = ft.TextField(
            hint_text="Binary search by sale ID...",
            prefix_icon=ft.Icons.SEARCH,
            on_change=self._on_search,
            border_color=T.BORDER,
            focused_border_color=T.PRIMARY,
            cursor_color=T.PRIMARY,
            text_style=ft.TextStyle(color=T.TEXT),
            hint_style=ft.TextStyle(color=T.MUTED),
            bgcolor=T.SURFACE_2,
            border_radius=10,
            content_padding=12,
            expand=True,
        )

        self.list_column = ft.Column(spacing=10, scroll=ft.ScrollMode.AUTO, expand=True)

    def build(self):
        return ft.Column([
            ft.Row([
                T.section_title("Sales", "Create orders and review history"),
                ft.Container(expand=True),
                T.primary_button("New sale", self._open_new_sale_dialog, icon=ft.Icons.POINT_OF_SALE),
            ]),
            ft.Container(height=12),
            T.card(self.search_field),
            ft.Container(height=12),
            T.card(self.list_column, expand=True),
        ], expand=True)

    def refresh(self):
        if self.search_id.strip():
            try:
                target = int(self.search_id.strip())
                found = SaleService.binary_search(target)
                sales = [found] if found else []
            except ValueError:
                sales = []
        else:
            sales = SaleService.list_all()
        self._render(sales)

    def _on_search(self, e):
        self.search_id = e.control.value or ""
        self.refresh()

    def _render(self, sales):
        self.list_column.controls.clear()
        if not sales:
            self.list_column.controls.append(ft.Container(
                padding=40,
                alignment=ft.alignment.center,
                content=ft.Column([
                    ft.Icon(ft.Icons.RECEIPT_LONG_OUTLINED, size=48, color=T.MUTED),
                    ft.Text("No sales found", color=T.MUTED, size=14),
                ], horizontal_alignment=ft.CrossAxisAlignment.CENTER, spacing=10),
            ))
        else:
            for s in sales:
                self.list_column.controls.append(self._sale_card(s))
        self.page.update()

    def _sale_card(self, s):
        items_text = ", ".join(
            f"{it.product.name if it.product else '?'} x{it.quantity}" for it in s.items
        )
        return ft.Container(
            padding=16,
            border_radius=12,
            bgcolor=T.SURFACE_2,
            border=ft.border.all(1, T.BORDER),
            content=ft.Column([
                ft.Row([
                    ft.Container(
                        padding=ft.padding.symmetric(horizontal=10, vertical=4),
                        border_radius=20,
                        bgcolor=T.PRIMARY + "33",
                        content=ft.Text(f"#{s.id}", color=T.PRIMARY, weight=ft.FontWeight.BOLD, size=12),
                    ),
                    ft.Text(s.customer_name, color=T.TEXT, weight=ft.FontWeight.BOLD, size=15),
                    ft.Container(expand=True),
                    ft.Text(f"${s.total:.2f}", color=T.ACCENT, weight=ft.FontWeight.BOLD, size=16),
                    ft.IconButton(
                        icon=ft.Icons.DELETE_OUTLINE, icon_color=T.DANGER,
                        tooltip="Delete sale (restores inventory)",
                        on_click=lambda e, sid=s.id: self._confirm_delete(sid),
                    ),
                ], spacing=10),
                ft.Row([
                    ft.Icon(ft.Icons.PHONE_OUTLINED, color=T.MUTED, size=14),
                    ft.Text(s.contact_number, color=T.MUTED, size=12),
                    ft.Container(width=8),
                    ft.Icon(ft.Icons.PLACE_OUTLINED, color=T.MUTED, size=14),
                    ft.Text(s.address, color=T.MUTED, size=12),
                ]),
                ft.Container(height=4),
                ft.Text(items_text, color=T.TEXT, size=12),
                ft.Text(s.created_at.strftime("%Y-%m-%d %H:%M"), color=T.MUTED, size=11),
            ], spacing=6),
        )

    # ---- New Sale dialog ----
    def _open_new_sale_dialog(self, e):
        self._cart = []
        products = ProductService.list_all()
        if not products:
            self._snack("Add at least one product before creating a sale", T.DANGER)
            return

        self.f_customer = T.text_field("Customer name")
        self.f_contact = T.text_field("Contact number")
        self.f_address = T.text_field("Address", multiline=True)

        self.product_dropdown = ft.Dropdown(
            label="Product",
            options=[ft.dropdown.Option(str(p.id), f"{p.name} (stock: {p.quantity})") for p in products if p.quantity > 0],
            border_color=T.BORDER,
            focused_border_color=T.PRIMARY,
            color=T.TEXT,
            label_style=ft.TextStyle(color=T.MUTED),
            bgcolor=T.SURFACE_2,
            border_radius=10,
            expand=True,
        )
        self.qty_field = T.text_field("Qty", value="1", width=90)

        self.cart_column = ft.Column(spacing=8)
        self.total_text = ft.Text("$0.00", color=T.ACCENT, weight=ft.FontWeight.BOLD, size=20)
        self.error_text = ft.Text("", color=T.DANGER, size=12)

        dlg = ft.AlertDialog(
            modal=True,
            bgcolor=T.SURFACE,
            title=ft.Text("New sale", color=T.TEXT, weight=ft.FontWeight.BOLD),
            content=ft.Container(
                width=560,
                content=ft.Column([
                    self.f_customer,
                    ft.Row([self.f_contact], spacing=10),
                    self.f_address,
                    ft.Divider(color=T.BORDER),
                    ft.Text("Add items", color=T.MUTED, size=12),
                    ft.Row([
                        self.product_dropdown,
                        self.qty_field,
                        ft.IconButton(
                            icon=ft.Icons.ADD_CIRCLE, icon_color=T.PRIMARY, icon_size=32,
                            on_click=self._add_to_cart,
                        ),
                    ], spacing=10),
                    ft.Container(
                        bgcolor=T.SURFACE_2, border_radius=10, padding=10,
                        content=ft.Column([
                            ft.Text("Cart", color=T.MUTED, size=12),
                            self.cart_column,
                        ], spacing=6),
                    ),
                    ft.Row([
                        ft.Text("Total", color=T.MUTED, size=14),
                        ft.Container(expand=True),
                        self.total_text,
                    ]),
                    self.error_text,
                ], spacing=12, scroll=ft.ScrollMode.AUTO, height=520, tight=True),
            ),
            actions=[
                T.ghost_button("Cancel", lambda e: self.page.close(dlg), color=T.MUTED),
                T.primary_button("Complete sale", lambda e: self._complete_sale(dlg)),
            ],
        )
        self.page.dialog = dlg
        self.page.open(dlg)
        self._render_cart()

    def _add_to_cart(self, e):
        if not self.product_dropdown.value:
            return
        try:
            qty = int(self.qty_field.value)
            if qty <= 0:
                raise ValueError
        except ValueError:
            self.error_text.value = "Quantity must be a positive number"
            self.page.update()
            return

        pid = int(self.product_dropdown.value)
        product = ProductService.get(pid)
        if not product:
            return

        already = sum(c["quantity"] for c in self._cart if c["product_id"] == pid)
        if already + qty > product.quantity:
            self.error_text.value = f"Only {product.quantity - already} more of '{product.name}' available"
            self.page.update()
            return

        # merge if existing
        for c in self._cart:
            if c["product_id"] == pid:
                c["quantity"] += qty
                break
        else:
            self._cart.append({
                "product_id": pid, "name": product.name,
                "price": product.price, "quantity": qty,
            })

        self.error_text.value = ""
        self.qty_field.value = "1"
        self._render_cart()

    def _render_cart(self):
        self.cart_column.controls.clear()
        total = 0.0
        if not self._cart:
            self.cart_column.controls.append(ft.Text("Cart is empty", color=T.MUTED, size=12))
        for idx, c in enumerate(self._cart):
            sub = c["price"] * c["quantity"]
            total += sub
            self.cart_column.controls.append(ft.Row([
                ft.Text(f"{c['name']}", color=T.TEXT, size=13, expand=True),
                ft.Text(f"x{c['quantity']}", color=T.MUTED, size=12),
                ft.Text(f"${sub:.2f}", color=T.ACCENT, size=13, weight=ft.FontWeight.W_600),
                ft.IconButton(
                    icon=ft.Icons.CLOSE, icon_size=16, icon_color=T.DANGER,
                    on_click=lambda e, i=idx: self._remove_from_cart(i),
                ),
            ]))
        self.total_text.value = f"${total:.2f}"
        self.page.update()

    def _remove_from_cart(self, idx):
        if 0 <= idx < len(self._cart):
            self._cart.pop(idx)
        self._render_cart()

    def _complete_sale(self, dlg):
        if not self.f_customer.value.strip():
            self.error_text.value = "Customer name is required"
            self.page.update(); return
        if not self.f_contact.value.strip():
            self.error_text.value = "Contact number is required"
            self.page.update(); return
        if not self.f_address.value.strip():
            self.error_text.value = "Address is required"
            self.page.update(); return
        if not self._cart:
            self.error_text.value = "Add at least one product to the cart"
            self.page.update(); return

        try:
            sid = SaleService.create(
                self.f_customer.value, self.f_contact.value, self.f_address.value,
                [{"product_id": c["product_id"], "quantity": c["quantity"]} for c in self._cart],
            )
            self.page.close(dlg)
            self._snack(f"Sale #{sid} recorded", T.SUCCESS)
            self.refresh()
            if self.on_change:
                self.on_change()
        except Exception as ex:
            self.error_text.value = str(ex)
            self.page.update()

    def _confirm_delete(self, sid):
        def do_delete(e):
            SaleService.delete(sid)
            self.page.close(dlg)
            self.refresh()
            if self.on_change:
                self.on_change()

        dlg = ft.AlertDialog(
            modal=True,
            bgcolor=T.SURFACE,
            title=ft.Text("Delete sale?", color=T.TEXT),
            content=ft.Text("Inventory will be restored for all items in this sale.", color=T.MUTED),
            actions=[
                T.ghost_button("Cancel", lambda e: self.page.close(dlg), color=T.MUTED),
                ft.ElevatedButton(
                    "Delete", on_click=do_delete,
                    style=ft.ButtonStyle(bgcolor=T.DANGER, color=ft.Colors.WHITE,
                                         shape=ft.RoundedRectangleBorder(radius=10),
                                         padding=ft.padding.symmetric(horizontal=20, vertical=18)),
                ),
            ],
        )
        self.page.dialog = dlg
        self.page.open(dlg)

    def _snack(self, message, color):
        self.page.snack_bar = ft.SnackBar(
            content=ft.Text(message, color=ft.Colors.WHITE),
            bgcolor=color,
        )
        self.page.snack_bar.open = True
        self.page.update()
