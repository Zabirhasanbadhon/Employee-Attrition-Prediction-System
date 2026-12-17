"""
Central design system — v3 "Light Paper".

Same API as before: only the palette and a couple of tweaks changed.
Every page in src/ picks this up automatically.
"""
import customtkinter as ctk


# ---------- Palette (LIGHT) ----------
COLORS = {
    # surfaces
    "bg_main":       "#F5F5F7",   # page background — warm off-white
    "bg_sidebar":    "#FFFFFF",   # sidebar is pure white, floats above bg
    "bg_card":       "#FFFFFF",   # cards
    "bg_secondary":  "#F8F8FA",   # inputs, nested surfaces
    "bg_hover":      "#F0F0F4",   # hover tint
    "border":        "#E5E5EA",
    "border_strong": "#D1D1D6",

    # accents
    "accent_primary":   "#6E4CFA",
    "accent_primary_h": "#5C3FE0",
    "accent_secondary": "#0891B2",

    # semantic
    "success": "#059669",
    "warning": "#D97706",
    "danger":  "#DC2626",

    # text
    "text_main":      "#111114",
    "text_secondary": "#6E6E78",
    "text_dim":       "#A0A0AB",

    # buttons use white text on accent
    "on_accent":      "#FFFFFF",
}


# ---------- Typography ----------
FONT_FAMILY = "Inter"
FONT_FALLBACK = "Segoe UI"

FONTS = {
    "title":     (FONT_FAMILY, 22, "bold"),
    "h1":        (FONT_FAMILY, 18, "bold"),
    "h2":        (FONT_FAMILY, 15, "bold"),
    "h3":        (FONT_FAMILY, 13, "bold"),
    "body":      (FONT_FAMILY, 12),
    "body_bold": (FONT_FAMILY, 12, "bold"),
    "small":     (FONT_FAMILY, 11),
    "tiny":      (FONT_FAMILY, 10),
    "mono":      ("Consolas", 11),
}

RADIUS = {"sm": 6, "md": 10, "lg": 14, "xl": 18}


# ---------- Widget primitives ----------
def card(parent, **kw):
    kw.setdefault("fg_color", COLORS["bg_card"])
    kw.setdefault("corner_radius", RADIUS["md"])
    kw.setdefault("border_width", 1)
    kw.setdefault("border_color", COLORS["border"])
    return ctk.CTkFrame(parent, **kw)


def surface(parent, **kw):
    kw.setdefault("fg_color", COLORS["bg_secondary"])
    kw.setdefault("corner_radius", RADIUS["sm"])
    kw.setdefault("border_width", 1)
    kw.setdefault("border_color", COLORS["border"])
    return ctk.CTkFrame(parent, **kw)


def label(parent, text, style="body", **kw):
    kw.setdefault("text_color", COLORS["text_main"])
    kw.setdefault("font", FONTS[style])
    return ctk.CTkLabel(parent, text=text, **kw)


def primary_button(parent, text, command=None, **kw):
    kw.setdefault("height", 36)
    kw.setdefault("corner_radius", RADIUS["sm"])
    kw.setdefault("font", FONTS["body_bold"])
    kw.setdefault("fg_color", COLORS["accent_primary"])
    kw.setdefault("hover_color", COLORS["accent_primary_h"])
    kw.setdefault("text_color", COLORS["on_accent"])
    kw.setdefault("border_width", 0)
    return ctk.CTkButton(parent, text=text, command=command, **kw)


def secondary_button(parent, text, command=None, **kw):
    kw.setdefault("height", 36)
    kw.setdefault("corner_radius", RADIUS["sm"])
    kw.setdefault("font", FONTS["body"])
    kw.setdefault("fg_color", COLORS["bg_card"])
    kw.setdefault("hover_color", COLORS["bg_hover"])
    kw.setdefault("text_color", COLORS["text_main"])
    kw.setdefault("border_width", 1)
    kw.setdefault("border_color", COLORS["border_strong"])
    return ctk.CTkButton(parent, text=text, command=command, **kw)


def ghost_button(parent, text, command=None, **kw):
    kw.setdefault("height", 32)
    kw.setdefault("corner_radius", RADIUS["sm"])
    kw.setdefault("font", FONTS["small"])
    kw.setdefault("fg_color", "transparent")
    kw.setdefault("hover_color", COLORS["bg_hover"])
    kw.setdefault("text_color", COLORS["text_secondary"])
    kw.setdefault("border_width", 0)
    return ctk.CTkButton(parent, text=text, command=command, **kw)


def danger_button(parent, text, command=None, **kw):
    kw.setdefault("height", 36)
    kw.setdefault("corner_radius", RADIUS["sm"])
    kw.setdefault("font", FONTS["body_bold"])
    kw.setdefault("fg_color", "#FFFFFF")
    kw.setdefault("hover_color", "#FEE2E2")
    kw.setdefault("text_color", COLORS["danger"])
    kw.setdefault("border_width", 1)
    kw.setdefault("border_color", "#FCA5A5")
    return ctk.CTkButton(parent, text=text, command=command, **kw)


def entry(parent, placeholder="", **kw):
    kw.setdefault("height", 36)
    kw.setdefault("corner_radius", RADIUS["sm"])
    kw.setdefault("font", FONTS["body"])
    kw.setdefault("fg_color", COLORS["bg_secondary"])
    kw.setdefault("border_color", COLORS["border"])
    kw.setdefault("border_width", 1)
    kw.setdefault("text_color", COLORS["text_main"])
    kw.setdefault("placeholder_text_color", COLORS["text_dim"])
    return ctk.CTkEntry(parent, placeholder_text=placeholder, **kw)


def dropdown(parent, values, default=None, **kw):
    kw.setdefault("height", 36)
    kw.setdefault("corner_radius", RADIUS["sm"])
    kw.setdefault("font", FONTS["body"])
    kw.setdefault("fg_color", COLORS["bg_secondary"])
    kw.setdefault("border_color", COLORS["border"])
    kw.setdefault("border_width", 1)
    kw.setdefault("button_color", COLORS["bg_secondary"])
    kw.setdefault("button_hover_color", COLORS["bg_hover"])
    kw.setdefault("dropdown_fg_color", COLORS["bg_card"])
    kw.setdefault("dropdown_hover_color", COLORS["bg_hover"])
    kw.setdefault("dropdown_text_color", COLORS["text_main"])
    kw.setdefault("text_color", COLORS["text_main"])
    if default is not None:
        kw.setdefault("variable", ctk.StringVar(value=default))
    return ctk.CTkComboBox(parent, values=values, **kw)


def divider(parent, pady=0, padx=0):
    f = ctk.CTkFrame(parent, height=1, fg_color=COLORS["border"])
    f.pack(fill="x", padx=padx, pady=pady)
    return f


def pill(parent, text, color=None, **kw):
    color = color or COLORS["accent_primary"]
    return ctk.CTkLabel(
        parent, text=text,
        fg_color=COLORS["bg_secondary"],
        text_color=color,
        corner_radius=RADIUS["sm"],
        font=FONTS["tiny"],
        padx=8, pady=3,
        **kw,
    )


def section_header(parent, title, subtitle=None):
    wrap = ctk.CTkFrame(parent, fg_color="transparent")
    label(wrap, title, style="title").pack(anchor="w")
    if subtitle:
        label(wrap, subtitle, style="small",
              text_color=COLORS["text_secondary"]).pack(anchor="w", pady=(2, 0))
    return wrap