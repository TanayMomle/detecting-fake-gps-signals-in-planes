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
