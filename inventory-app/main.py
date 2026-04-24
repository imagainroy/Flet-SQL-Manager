import os
import flet as ft

from database.db import init_db
from services.product_service import ProductService
from services.sale_service import SaleService
from ui import theme as T
from ui.products_view import ProductsView
from ui.sales_view import SalesView


def main(page: ft.Page):
    page.title = "Stockwise — Inventory & Sales"
    page.bgcolor = T.BG
    page.padding = 0
    page.theme_mode = ft.ThemeMode.DARK

    init_db()

    # State holders
    content_holder = ft.Container(expand=True, padding=24)

    products_view = ProductsView(page)
    sales_view = SalesView(page)

    # Stat cards (refreshed)
    products_count = ft.Text("0", size=22, color=T.TEXT, weight=ft.FontWeight.BOLD)
    sales_count = ft.Text("0", size=22, color=T.TEXT, weight=ft.FontWeight.BOLD)
    revenue_text = ft.Text("$0.00", size=22, color=T.TEXT, weight=ft.FontWeight.BOLD)
    low_stock_count = ft.Text("0", size=22, color=T.TEXT, weight=ft.FontWeight.BOLD)

    def refresh_stats():
        products = ProductService.list_all()
        sales = SaleService.list_all()
        products_count.value = str(len(products))
        sales_count.value = str(len(sales))
        revenue_text.value = f"${sum(s.total for s in sales):.2f}"
        low_stock_count.value = str(len(ProductService.low_stock()))
        page.update()

    products_view.on_change = refresh_stats
    sales_view.on_change = refresh_stats

    def stat(title, value_ctrl, icon, color):
        return ft.Container(
            bgcolor=T.SURFACE,
            border_radius=16,
            padding=18,
            border=ft.border.all(1, T.BORDER),
            expand=True,
            content=ft.Row([
                ft.Container(
                    width=48, height=48,
                    border_radius=12,
                    bgcolor=color + "22",
                    content=ft.Icon(icon, color=color, size=24),
                    alignment=ft.alignment.center,
                ),
                ft.Column([
                    ft.Text(title, size=12, color=T.MUTED, weight=ft.FontWeight.W_500),
                    value_ctrl,
                ], spacing=2, tight=True),
            ], spacing=14),
        )

    stats_row = ft.Row([
        stat("Total products", products_count, ft.Icons.INVENTORY_2_OUTLINED, T.PRIMARY),
        stat("Total sales", sales_count, ft.Icons.RECEIPT_LONG_OUTLINED, T.ACCENT),
        stat("Revenue", revenue_text, ft.Icons.PAYMENTS_OUTLINED, T.SUCCESS),
        stat("Low stock", low_stock_count, ft.Icons.WARNING_AMBER_ROUNDED, T.WARNING),
    ], spacing=14)

    # Sidebar
    nav_buttons = []

    def make_nav(label, icon, key):
        btn = ft.Container(
            padding=ft.padding.symmetric(horizontal=14, vertical=12),
            border_radius=10,
            bgcolor=ft.Colors.TRANSPARENT,
            content=ft.Row([
                ft.Icon(icon, color=T.MUTED, size=18),
                ft.Text(label, color=T.MUTED, size=13, weight=ft.FontWeight.W_600),
            ], spacing=12),
            on_click=lambda e: switch(key),
            data=key,
            ink=True,
        )
        nav_buttons.append(btn)
        return btn

    def switch(key):
        for b in nav_buttons:
            active = b.data == key
            b.bgcolor = T.PRIMARY + "22" if active else ft.Colors.TRANSPARENT
            b.content.controls[0].color = T.PRIMARY if active else T.MUTED
            b.content.controls[1].color = T.TEXT if active else T.MUTED

        if key == "products":
            content_holder.content = ft.Column([
                stats_row,
                ft.Container(height=20),
                products_view.build(),
            ], expand=True)
            page.update()
            products_view.refresh()
        else:
            content_holder.content = ft.Column([
                stats_row,
                ft.Container(height=20),
                sales_view.build(),
            ], expand=True)
            page.update()
            sales_view.refresh()
        refresh_stats()

    sidebar = ft.Container(
        width=240,
        bgcolor=T.SURFACE,
        border=ft.border.only(right=ft.border.BorderSide(1, T.BORDER)),
        padding=20,
        content=ft.Column([
            ft.Row([
                ft.Container(
                    width=36, height=36, border_radius=10,
                    gradient=ft.LinearGradient(
                        colors=[T.PRIMARY, T.ACCENT],
                        begin=ft.alignment.top_left, end=ft.alignment.bottom_right,
                    ),
                    alignment=ft.alignment.center,
                    content=ft.Icon(ft.Icons.AUTO_GRAPH, color=ft.Colors.WHITE, size=20),
                ),
                ft.Column([
                    ft.Text("Stockwise", size=16, weight=ft.FontWeight.BOLD, color=T.TEXT),
                    ft.Text("Inventory OS", size=10, color=T.MUTED),
                ], spacing=0, tight=True),
            ], spacing=10),
            ft.Container(height=24),
            ft.Text("MENU", size=10, color=T.MUTED, weight=ft.FontWeight.W_700),
            make_nav("Products", ft.Icons.INVENTORY_2_OUTLINED, "products"),
            make_nav("Sales", ft.Icons.POINT_OF_SALE, "sales"),
            ft.Container(expand=True),
            ft.Container(
                padding=14, border_radius=12,
                bgcolor=T.SURFACE_2,
                content=ft.Column([
                    ft.Row([
                        ft.Icon(ft.Icons.LIGHTBULB_OUTLINE, color=T.WARNING, size=16),
                        ft.Text("Tip", color=T.TEXT, size=12, weight=ft.FontWeight.BOLD),
                    ], spacing=6),
                    ft.Text(
                        "Inventory deducts automatically when you complete a sale, and restores if a sale is deleted.",
                        color=T.MUTED, size=11,
                    ),
                ], spacing=6),
            ),
        ], expand=True),
    )

    page.add(ft.Row([sidebar, content_holder], expand=True, spacing=0))
    switch("products")


if __name__ == "__main__":
    port = int(os.environ.get("PORT", "5000"))
    ft.app(
        target=main,
        view=None,
        port=port,
        host="0.0.0.0",
        web_renderer=ft.WebRenderer.CANVAS_KIT,
        route_url_strategy="hash",
    )
