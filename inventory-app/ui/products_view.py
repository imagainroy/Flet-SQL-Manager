import base64
import flet as ft
from services.product_service import ProductService
from ui import theme as T


class ProductsView:
    def __init__(self, page: ft.Page, on_change=None):
        self.page = page
        self.on_change = on_change
        self.search_value = ""
        self._pending_image = None
        self._editing_id = None

        self.search_field = ft.TextField(
            hint_text="Search by name or SKU...",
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

        self.file_picker = ft.FilePicker(on_result=self._on_file_picked)
        self.page.overlay.append(self.file_picker)

    def build(self):
        return ft.Column([
            ft.Row([
                T.section_title("Products", "Manage your inventory catalog"),
                ft.Container(expand=True),
                T.primary_button("Add product", self._open_add_dialog, icon=ft.Icons.ADD),
            ]),
            ft.Container(height=12),
            T.card(ft.Row([
                self.search_field,
                ft.Container(width=8),
                ft.IconButton(
                    icon=ft.Icons.WARNING_AMBER_ROUNDED,
                    icon_color=T.WARNING,
                    tooltip="Show only low-stock items",
                    on_click=self._show_low_stock,
                    style=ft.ButtonStyle(
                        bgcolor=T.WARNING + "22",
                        shape=ft.RoundedRectangleBorder(radius=10),
                        padding=14,
                    ),
                ),
            ])),
            ft.Container(height=12),
            T.card(self.list_column, expand=True),
        ], expand=True)

    def refresh(self):
        products = ProductService.search(self.search_value)
        self._render_list(products)

    def _render_list(self, products):
        self.list_column.controls.clear()
        if not products:
            self.list_column.controls.append(ft.Container(
                padding=40,
                alignment=ft.alignment.center,
                content=ft.Column([
                    ft.Icon(ft.Icons.INVENTORY_2_OUTLINED, size=48, color=T.MUTED),
                    ft.Text("No products yet", color=T.MUTED, size=14),
                ], horizontal_alignment=ft.CrossAxisAlignment.CENTER, spacing=10),
            ))
        else:
            for p in products:
                self.list_column.controls.append(self._product_row(p))
        self.page.update()

    def _product_row(self, p):
        if p.image:
            b64 = base64.b64encode(p.image).decode()
            avatar = ft.Container(
                width=56, height=56,
                border_radius=12,
                content=ft.Image(src_base64=b64, fit=ft.ImageFit.COVER, border_radius=12),
                clip_behavior=ft.ClipBehavior.HARD_EDGE,
            )
        else:
            avatar = ft.Container(
                width=56, height=56,
                border_radius=12,
                bgcolor=T.PRIMARY + "22",
                alignment=ft.alignment.center,
                content=ft.Icon(ft.Icons.IMAGE_OUTLINED, color=T.PRIMARY, size=24),
            )

        low = p.quantity <= p.threshold
        stock_chip = ft.Container(
            padding=ft.padding.symmetric(horizontal=10, vertical=4),
            border_radius=20,
            bgcolor=(T.DANGER if low else T.SUCCESS) + "22",
            content=ft.Text(
                f"{p.quantity} in stock" + (" • Low" if low else ""),
                color=T.DANGER if low else T.SUCCESS,
                size=11, weight=ft.FontWeight.W_600,
            ),
        )

        return ft.Container(
            padding=14,
            border_radius=12,
            bgcolor=T.SURFACE_2,
            border=ft.border.all(1, T.BORDER),
            content=ft.Row([
                avatar,
                ft.Column([
                    ft.Text(p.name, size=15, weight=ft.FontWeight.BOLD, color=T.TEXT),
                    ft.Row([
                        ft.Text(f"SKU: {p.sku}", size=11, color=T.MUTED),
                        ft.Text("•", size=11, color=T.MUTED),
                        ft.Text(f"${p.price:.2f}", size=11, color=T.ACCENT, weight=ft.FontWeight.W_600),
                    ], spacing=8),
                ], spacing=4, expand=True),
                stock_chip,
                ft.IconButton(
                    icon=ft.Icons.EDIT_OUTLINED, icon_color=T.ACCENT,
                    on_click=lambda e, pid=p.id: self._open_edit_dialog(pid),
                ),
                ft.IconButton(
                    icon=ft.Icons.DELETE_OUTLINE, icon_color=T.DANGER,
                    on_click=lambda e, pid=p.id: self._confirm_delete(pid),
                ),
            ], spacing=14, alignment=ft.MainAxisAlignment.START),
        )

    def _on_search(self, e):
        self.search_value = e.control.value or ""
        self.refresh()

    def _show_low_stock(self, e):
        self._render_list(ProductService.low_stock())

    # --- Dialog ---
    def _open_add_dialog(self, e):
        self._editing_id = None
        self._pending_image = None
        self._open_form_dialog(title="Add product")

    def _open_edit_dialog(self, pid):
        p = ProductService.get(pid)
        if not p:
            return
        self._editing_id = pid
        self._pending_image = None
        self._open_form_dialog(title="Edit product", product=p)

    def _open_form_dialog(self, title, product=None):
        self.f_name = T.text_field("Name", value=product.name if product else "")
        self.f_sku = T.text_field("SKU", value=product.sku if product else "")
        self.f_price = T.text_field("Price", value=str(product.price) if product else "0")
        self.f_qty = T.text_field("Quantity", value=str(product.quantity) if product else "0")
        self.f_threshold = T.text_field("Low-stock threshold", value=str(product.threshold) if product else "5")

        self.image_preview = ft.Container(
            width=80, height=80, border_radius=12,
            bgcolor=T.SURFACE_2,
            alignment=ft.alignment.center,
            content=ft.Icon(ft.Icons.IMAGE_OUTLINED, color=T.MUTED),
        )
        if product and product.image:
            b64 = base64.b64encode(product.image).decode()
            self.image_preview.content = ft.Image(src_base64=b64, fit=ft.ImageFit.COVER, width=80, height=80, border_radius=12)

        self.error_text = ft.Text("", color=T.DANGER, size=12)

        dlg = ft.AlertDialog(
            modal=True,
            bgcolor=T.SURFACE,
            title=ft.Text(title, color=T.TEXT, weight=ft.FontWeight.BOLD),
            content=ft.Container(
                width=460,
                content=ft.Column([
                    self.f_name,
                    self.f_sku,
                    ft.Row([self.f_price, self.f_qty], spacing=10),
                    self.f_threshold,
                    ft.Row([
                        self.image_preview,
                        ft.Column([
                            ft.Text("Product picture", color=T.MUTED, size=12),
                            T.ghost_button("Choose image", lambda e: self.file_picker.pick_files(
                                allow_multiple=False, allowed_extensions=["png", "jpg", "jpeg", "webp", "gif"]
                            ), icon=ft.Icons.UPLOAD_FILE, color=T.ACCENT),
                        ], spacing=4),
                    ], spacing=14),
                    self.error_text,
                ], spacing=12, tight=True),
            ),
            actions=[
                T.ghost_button("Cancel", lambda e: self._close_dialog(dlg), color=T.MUTED),
                T.primary_button("Save", lambda e: self._save_product(dlg)),
            ],
        )
        self.page.dialog = dlg
        self.page.open(dlg)

    def _close_dialog(self, dlg):
        self.page.close(dlg)

    def _on_file_picked(self, e: ft.FilePickerResultEvent):
        if not e.files:
            return
        path = e.files[0].path
        try:
            with open(path, "rb") as f:
                self._pending_image = f.read()
            b64 = base64.b64encode(self._pending_image).decode()
            self.image_preview.content = ft.Image(src_base64=b64, fit=ft.ImageFit.COVER, width=80, height=80, border_radius=12)
            self.page.update()
        except Exception as ex:
            self.error_text.value = f"Could not read image: {ex}"
            self.page.update()

    def _validate(self):
        if not self.f_name.value.strip():
            return "Name is required"
        if not self.f_sku.value.strip():
            return "SKU is required"
        try:
            if float(self.f_price.value) < 0:
                return "Price must be >= 0"
            if int(self.f_qty.value) < 0:
                return "Quantity must be >= 0"
            if int(self.f_threshold.value) < 0:
                return "Threshold must be >= 0"
        except ValueError:
            return "Price, quantity and threshold must be numbers"
        return None

    def _save_product(self, dlg):
        err = self._validate()
        if err:
            self.error_text.value = err
            self.page.update()
            return
        try:
            if self._editing_id:
                ProductService.update(
                    self._editing_id,
                    self.f_name.value, self.f_sku.value,
                    self.f_price.value, self.f_qty.value, self.f_threshold.value,
                    image_bytes=self._pending_image, keep_image=True,
                )
            else:
                ProductService.create(
                    self.f_name.value, self.f_sku.value,
                    self.f_price.value, self.f_qty.value, self.f_threshold.value,
                    image_bytes=self._pending_image,
                )
            self._close_dialog(dlg)
            self.refresh()
            if self.on_change:
                self.on_change()
        except Exception as ex:
            self.error_text.value = str(ex)
            self.page.update()

    def _confirm_delete(self, pid):
        def do_delete(e):
            ProductService.delete(pid)
            self.page.close(dlg)
            self.refresh()
            if self.on_change:
                self.on_change()

        dlg = ft.AlertDialog(
            modal=True,
            bgcolor=T.SURFACE,
            title=ft.Text("Delete product?", color=T.TEXT),
            content=ft.Text("This action cannot be undone.", color=T.MUTED),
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
