"""Draws the two maps of the web page: the moving one and the still one with all wrong positions."""
import plotly.graph_objects as go

from jump_rule import NEAR_KM
from map_data import km_east_north
from page_look import CLEAR, INK, LINE, PAPER, WRONG, plain_chart

RINGS_KM = 50, 100, NEAR_KM
# picked by hand from towns.csv, so that no name touches another one on a phone. The second word is the side of the name
TOWNS = {"Meerut": "middle right", "Panipat": "middle right", "Rohtak": "middle left", "Aligarh": "top center", "Alwar": "bottom center",
         "Mathura": "bottom center"}
# 361 pictures at a tenth of a second each make 36 seconds
PICTURE_MS = 100
# a stop on the slider for every third picture, so every 30 seconds
SLIDER_STEP = 3
HOVER = "%{x} km east, %{y} km north<extra></extra>"


def empty_map(towns):
    """rings around Delhi airport and six towns, with the same scale to the east and to the north"""
    chart = plain_chart()
    axis = dict(range=[-NEAR_KM - 8, NEAR_KM + 8], tickvals=[-150, -100, -50, 0, 50, 100, 150], showgrid=False, mirror=True, showline=True,
                ticks="outside", constrain="domain", title_standoff=6)
    chart.update_xaxes(axis, title_text="km east of Delhi airport")
    chart.update_yaxes(axis, title_text="km north of Delhi airport", scaleanchor="x")
    for km in RINGS_KM:
        chart.add_shape(type="circle", x0=-km, x1=km, y0=-km, y1=km, line=dict(color=LINE, width=1), layer="below")
    chart.add_scatter(x=[0] * len(RINGS_KM), y=[-km for km in RINGS_KM], text=[f"{km} km" for km in RINGS_KM], textposition="top center", mode="text",
                      textfont_size=11, hoverinfo="skip", showlegend=False)
    towns = towns.set_index("town").loc[list(TOWNS)]
    east, north = km_east_north(towns.lat, towns.lon)
    chart.add_scatter(x=east.round(1).tolist(), y=north.round(1).tolist(), text=list(TOWNS), textposition=list(TOWNS.values()), mode="markers+text",
                      marker=dict(symbol="square-open", size=6, color=INK), textfont_size=12, hoverinfo="skip", showlegend=False)
    chart.add_scatter(x=[0], y=[0], text=["Delhi airport"], textposition="bottom left", mode="markers+text", textfont_size=12,
                      marker=dict(symbol="circle-cross-open", size=13, color=INK), hoverinfo="skip", showlegend=False)
    return chart


def one_picture(rows):
    """the places of the three moving layers. A layer without a place gets an empty one, or Plotly would drop it from the legend"""
    good, wrong = rows[~rows.wrong], rows[rows.wrong]
    line_x, line_y = [], []
    for row in wrong.itertuples():
        # the empty place at the end keeps the lines of two planes apart
        line_x += [row.good_km_east, row.km_east, None]
        line_y += [row.good_km_north, row.km_north, None]
    places = (good.km_east.tolist(), good.km_north.tolist()), (line_x, line_y), (wrong.km_east.tolist(), wrong.km_north.tolist())
    return [go.Scatter(x=x or [None], y=y or [None]) for x, y in places]


def play(duration):
    return dict(mode="immediate", fromcurrent=True, frame=dict(duration=duration, redraw=False), transition=dict(duration=0))


def moving_map(table, towns):
    chart = empty_map(towns)
    still = len(chart.data)
    layers = [one_picture(rows) for _, rows in table.groupby("picture")]
    times = table.groupby("picture").time_india.first()
    good, line, wrong = one_picture(table[table.picture == 0])
    chart.add_trace(good.update(name="position makes sense", mode="markers", marker=dict(color=INK, size=7), hovertemplate=HOVER))
    chart.add_trace(line.update(name="from the last position that made sense", mode="lines", line=dict(color=INK, width=1, dash="dot"), hoverinfo="skip"))
    chart.add_trace(wrong.update(name="wrong position", mode="markers", marker=dict(color=WRONG, size=11, symbol="diamond"), hovertemplate=HOVER))
    moving = list(range(still, still + 3))
    chart.frames = [go.Frame(name=str(number), data=layer, traces=moving) for number, layer in enumerate(layers)]

    chart.update_layout(
        margin=dict(l=56, r=8, t=66, b=132),
        updatemenus=[dict(type="buttons", direction="left", showactive=False, x=0, y=0, xanchor="left", yanchor="top", pad=dict(t=50), bgcolor=PAPER, bordercolor=INK,
                          buttons=[dict(label="Play", method="animate", args=[None, play(PICTURE_MS)]),
                                   dict(label="Pause", method="animate", args=[[None], play(0)])])],
        sliders=[dict(x=0, y=0, len=1, xanchor="left", yanchor="top", pad=dict(t=58, b=0, l=6, r=6), ticklen=0, minorticklen=0, tickcolor=CLEAR, font_color=CLEAR,
                      bgcolor=LINE, bordercolor=LINE, activebgcolor=INK,
                      # offset is the space below the time. The usual 10 puts the knob so close to the buttons that a finger hits both
                      currentvalue=dict(prefix="Indian time ", xanchor="right", offset=26, font=dict(size=15, color=INK)),
                      steps=[dict(label=times[number], method="animate", args=[[str(number)], play(0)]) for number in times.index[::SLIDER_STEP]])])
    return chart


def still_map(positions, towns, places, planes):
    """all wrong positions of the hour in one picture. places are the two biggest crowded places, planes says how many claimed to be there"""
    chart = empty_map(towns)
    chart.add_scatter(x=positions.km_east.tolist(), y=positions.km_north.tolist(), mode="markers", hovertemplate=HOVER, showlegend=False,
                      marker=dict(color=WRONG, size=8, symbol="diamond", opacity=0.35))
    east, north = km_east_north(places.lat, places.lon)
    # one name goes up and one goes down, so that they stay clear of Meerut
    for x, y, count, down in zip(east, north, planes, (-30, 22)):
        chart.add_annotation(x=round(x, 1), y=round(y, 1), text=f"{count} planes", ax=48, ay=down, showarrow=True, arrowhead=0, arrowwidth=1, arrowcolor=INK, standoff=7)
    return chart.update_layout(margin=dict(l=56, r=8, t=10, b=48))
