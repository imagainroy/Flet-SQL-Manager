import flet as ft

PRIMARY = "#7C3AED"
PRIMARY_DARK = "#5B21B6"
ACCENT = "#22D3EE"
BG = "#0B1020"
SURFACE = "#141A2E"
SURFACE_2 = "#1B2340"
TEXT = "#E5E7EB"
MUTED = "#9CA3AF"
SUCCESS = "#10B981"
DANGER = "#EF4444"
WARNING = "#F59E0B"
BORDER = "#252C45"


def card(content, padding=20, expand=False):
    return ft.Container(
        content=content,
        bgcolor=SURFACE,
        border_radius=16,
        padding=padding,
        border=ft.border.all(1, BORDER),
        expand=expand,
        shadow=ft.BoxShadow(
            spread_radius=0, blur_radius=20,
            color="#00000040", offset=ft.Offset(0, 6),
        ),
    )


def stat_card(title, value, icon, color):
    return ft.Container(
        bgcolor=SURFACE,
        border_radius=16,
        padding=18,
        border=ft.border.all(1, BORDER),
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
                ft.Text(title, size=12, color=MUTED, weight=ft.FontWeight.W_500),
                ft.Text(value, size=22, color=TEXT, weight=ft.FontWeight.BOLD),
            ], spacing=2, tight=True),
        ], spacing=14),
    )


def primary_button(text, on_click, icon=None):
    return ft.ElevatedButton(
        text=text,
        icon=icon,
        on_click=on_click,
        style=ft.ButtonStyle(
            bgcolor=PRIMARY,
            color=ft.Colors.WHITE,
            padding=ft.padding.symmetric(horizontal=20, vertical=18),
            shape=ft.RoundedRectangleBorder(radius=10),
            elevation=0,
        ),
    )


def ghost_button(text, on_click, icon=None, color=None):
    return ft.TextButton(
        text=text,
        icon=icon,
        on_click=on_click,
        style=ft.ButtonStyle(
            color=color or TEXT,
            padding=ft.padding.symmetric(horizontal=14, vertical=14),
            shape=ft.RoundedRectangleBorder(radius=10),
        ),
    )


def text_field(label, value="", hint=None, password=False, multiline=False, width=None):
    return ft.TextField(
        label=label,
        value=value,
        hint_text=hint,
        password=password,
        multiline=multiline,
        min_lines=3 if multiline else 1,
        max_lines=5 if multiline else 1,
        width=width,
        border_color=BORDER,
        focused_border_color=PRIMARY,
        cursor_color=PRIMARY,
        label_style=ft.TextStyle(color=MUTED, size=12),
        text_style=ft.TextStyle(color=TEXT, size=14),
        bgcolor=SURFACE_2,
        border_radius=10,
        content_padding=14,
    )


def section_title(text, subtitle=None):
    return ft.Column([
        ft.Text(text, size=22, weight=ft.FontWeight.BOLD, color=TEXT),
        ft.Text(subtitle or "", size=12, color=MUTED),
    ], spacing=2)
