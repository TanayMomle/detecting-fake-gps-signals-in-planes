"""The colours, the font and the plain chart that everything on the web page shares."""
import plotly.graph_objects as go

PAPER = "#f7f4ea"
INK = "#14284b"
LINE = "#a9b7c6"
# magenta means "wrong position" everywhere on the page, so nothing else may use it
WRONG = "#c2187a"
# these two stay apart for colour-blind readers and on the paper colour
FIRST, SECOND = "#2a5a9c", "#b5791c"
CLEAR = "rgba(0,0,0,0)"
# a serif font that Windows and Apple have, other systems take their own
FONT = "'Palatino Linotype', Palatino, serif"


def plain_chart():
    """an empty chart that can't be moved or zoomed, so a finger on it still scrolls the page"""
    chart = go.Figure()
    chart.update_layout(template="none", paper_bgcolor=PAPER, plot_bgcolor=PAPER, font=dict(family=FONT, size=13, color=INK),
                        dragmode=False, hoverlabel=dict(bgcolor=PAPER, bordercolor=LINE, font=dict(family=FONT, color=INK)),
                        legend=dict(orientation="h", bgcolor=CLEAR, x=0, y=1.01, xanchor="left", yanchor="bottom", itemclick=False, itemdoubleclick=False))
    chart.update_xaxes(fixedrange=True, showgrid=False, zeroline=False, linecolor=LINE, tickcolor=LINE, ticks="outside", ticklen=4, title_font_size=13)
    chart.update_yaxes(fixedrange=True, gridcolor=LINE, gridwidth=0.5, zeroline=False, linecolor=LINE, title_font_size=13)
    return chart


# 32px is the free space at both sides of a phone. The map is a square of at most 480 px, so that it fits on a laptop screen together
# with its buttons, and the rest of each height is what its axes, legend and slider need
STYLE = f"""
body {{ margin: 0; background: {PAPER}; color: {INK}; font: 17px/1.55 {FONT}; }}
main {{ max-width: 680px; margin: 0 auto; padding: 24px 16px 48px; }}
h1 {{ font-size: 1.7rem; line-height: 1.25; font-weight: normal; margin: 0 0 12px; }}
h2 {{ font-size: 1.3rem; font-weight: normal; margin: 44px 0 8px; }}
h3 {{ font-size: 1.05rem; font-weight: normal; font-style: italic; margin: 28px 0 8px; }}
p, ul {{ margin: 0 0 14px; }}
ul {{ padding-left: 20px; }}
li {{ margin-bottom: 6px; }}
a {{ color: {INK}; }}
figure {{ margin: 18px 0 22px; }}
figcaption {{ font-style: italic; font-size: 0.95rem; margin-top: 8px; }}
.map {{ max-width: 480px; }}
.moving {{ height: calc(min(480px, 100vw - 32px) + 134px); }}
.still {{ height: calc(min(480px, 100vw - 32px) - 6px); }}
.chart {{ height: 340px; }}
table {{ border-collapse: collapse; width: 100%; font-size: 0.92rem; line-height: 1.35; margin-bottom: 14px; }}
th, td {{ text-align: left; vertical-align: top; font-weight: normal; padding: 6px 8px 6px 0; border-bottom: 1px solid {LINE}; }}
"""
