"""The words of the web page. Numbers come in from page_numbers.py or from the constants of the checks, none is typed here."""
from html import escape

import pandas as pd

from gps_height import TOO_LOW_FT
from jump_rule import FARTHEST_KM, NEAR_KM
from map_data import OLDEST
from mark_days import FEWEST_PLANES
from one_plane import INDIA

REPO = "https://github.com/TanayMomle/detecting-fake-gps-signals-in-planes"
TITLE = "Detecting fake GPS signals in planes"


def figure(size, drawing, label, caption, role="img"):
    """a chart with its sentence below. label is read out to people who can't see the chart"""
    return f'<figure><div class="{size}" role="{role}" aria-label="{escape(label)}">{drawing}</div><figcaption>{caption}</figcaption></figure>'


def intro():
    return f"""<h1>{TITLE}</h1>
<p>A plane works out where it is from GPS signals and sends its position out every few seconds. A fake GPS signal makes it claim a wrong place, and this project finds such planes in open flight data from India.</p>"""


def map_section(n, moving, still):
    moving_label = (f"Moving map of the area up to {NEAR_KM} km around Delhi airport on {n['hour_day']} from {n['hour_start']} to {n['hour_end']} Indian time. "
                    f"{n['on_map']} planes appear, and {n['wrong_on_map']} of them show a wrong position for a while.")
    still_label = (f"Map with all wrong positions of the hour. Most lie in two small groups, one near Meerut with {n['near_meerut']} planes "
                   f"and one close to Delhi airport with {n['near_airport']} planes.")
    return f"""<h2>The busiest hour near Delhi</h2>
<p>On {n['hour_day']}, between {n['hour_start']} and {n['hour_end']} Indian time, the three checks of this project caught {n['caught']} planes near Delhi airport. Press Play to watch the hour in under a minute.</p>
{figure("map moving", moving, moving_label, "Planes on their way suddenly claim to be near Meerut or close to the airport.", role="group")}
<p>A plane is drawn at its last report for at most {OLDEST.seconds} seconds. Its position counts as wrong when it jumps to a place where fewer planes flew on normal days, and it stays wrong until the plane jumps back. {n['wrong_on_map']} planes have a wrong position on this map.</p>
<p>{n['caught_and_wrong']} of these are among the {n['caught']} caught planes. The other {n['wrong_not_caught']} sent too few reports for the checks. {n['caught_not_wrong']} caught planes never turn magenta: {n['no_big_jump']} of them had no jump of more than {FARTHEST_KM} km and were caught by the miss check or the drift check, and for the rest the data doesn't show which positions were wrong. A dark plane can also be wrong, for example when it had been silent for a long time before it showed up at the wrong place.</p>
<p>The three checks are simple rules. The jump rule finds a plane that is suddenly more than {FARTHEST_KM} km away, farther than a passenger plane can fly in that time. The miss check compares each position with the place where the plane should be by its speed and direction. The drift check adds up small misses that all point the same way.</p>
<h3>All wrong positions of this hour</h3>
{figure("map still", still, still_label, f"{n['near_meerut']} planes claimed to be at the same place, {n['km_to_meerut']} km from the middle of Meerut, and {n['near_airport']} at another one close to the airport.")}"""


def jump_section(n, chart):
    morning = f"{pd.Timestamp(0) + INDIA:%H:%M}"
    label = (f"Bars for {n['practice_days']} days. Near Delhi the jump rule caught planes from {n['first_jump_day']} to {n['last_jump_day']}, "
             f"at most {n['most_jumps']} on one day. The highest number at any other airport is {n['most_jumps_elsewhere']}.")
    return f"""<h2>Planes with a big jump on each day</h2>
<p>The jump rule ran on {n['practice_days']} days within {NEAR_KM} km of six airports: Delhi, Mumbai, Bengaluru, Hyderabad, Kolkata and Chennai. A day here runs from {morning} to {morning} the next morning in India.</p>
{figure("chart", chart, label, f"Only near Delhi did many planes jump, from {n['first_jump_day']} to {n['last_jump_day']}.")}"""


def size_section(n, chart):
    caught = f"{n['small_caught']} of 100 jumps of {n['small_km']} km and {n['large_caught']} of 100 jumps of {n['large_km']} km"
    return f"""<h2>How big a fake has to be</h2>
<p>To measure this, a program puts made fakes into copies of normal flights, {n['fakes']:,} for each kind and size. A jump moves the plane at once. A drift moves it a little more with every report.</p>
{figure("chart", chart, f"Two lines, one for jumps and one for drifts. Both rise with the size of the fake. The checks catch {caught}.", f"The checks catch {caught}, so a small fake often stays unseen.")}"""


def opinion_section(n, chart):
    label = (f"Bars for {n['practice_days']} days near Delhi. The planes caught by the checks and the planes with a wrong GPS height are both many on the same days. "
             f"On {n['most_caught_day']} it was {n['most_caught']} and {n['wrong_height_that_day']} planes.")
    return f"""<h2>A second opinion</h2>
<p>A plane sends two heights, one from GPS and one from the air pressure. I call the GPS height wrong when it is {TOO_LOW_FT:,} ft or more below the other one. The checks never use the GPS height, so it can show if they are right.</p>
{figure("chart", chart, label, f"Both numbers are high on the same days, with {n['most_caught']} caught planes and {n['wrong_height_that_day']} planes with a wrong GPS height on {n['most_caught_day']}.")}"""


def marks_table(n, marks):
    rows = []
    for number, mark in enumerate(marks.itertuples(), start=1):
        # mark 3 leaves out the airport days that were marked, so the number with all flights stands next to it
        extra = f"<br>{n['all_flights_rate']} with all flights" if number == 3 else ""
        rows.append(f"<tr><th scope='row'>{escape(mark.mark)}</th><td>{mark.needed}</td><td>{mark.old_way_practice}</td>"
                    f"<td>{mark.old_way_fair}{extra}</td><td>{mark.old_way_state}</td></tr>")
    head = "".join(f"<th scope='col'>{name}</th>" for name in ("Pass mark", "Needed", "Practice days", "Closed days", "Result"))
    return f"<table><thead><tr>{head}</tr></thead><tbody>{''.join(rows)}</tbody></table>"


def fair_section(n, marks):
    return f"""<h2>Result of the fair test</h2>
<p>I fixed the pass marks and the limits first. Then the method ran one time on {n['closed_days']} closed days from {n['closed_year']}. I had not looked at these days before the test. They have {n['closed_flights']:,} flights.</p>
{marks_table(n, marks)}
<p>{n['marks_passed']} of these {n['marks']} marks passed and {n['marks_failed']} failed. Mark 3 leaves out the flights of marked airport days, by a rule from before the test. With all flights it is {n['all_flights_rate']} wrong alarms in 1,000, far more than the mark allows.</p>
<p>An airport is marked for a day when {FEWEST_PLANES} or more planes near it get an alarm within an hour. On the closed days the GPS height shows {n['real_events'] or "no"} real event at any airport, but the method marked {n['marked_airport_days']} airport days.</p>"""


def late_section(n, chart):
    label = (f"Reports in each second on {n['batch_day']}. Near Hyderabad {n['quiet_reports']} report came in during {n['quiet_seconds']} seconds, then {n['burst_reports']} in {n['burst_seconds']} seconds. "
             "Near the other airports the reports went on all the time.")
    return f"""<h2>Why one mark failed</h2>
<p>The cause was looked for after the test, and this changes no result. Many reports near Hyderabad got a time stamp that was too late, so a plane seemed to stand still and then to jump ahead. On the {n['marked_airport_days']} wrongly marked airport days {n['mistake_flights_on_path']} of {n['mistake_flights']} caught flights never left their own path.</p>
{figure("chart", chart, label, f"For {n['quiet_seconds']} seconds from {n['quiet_from']} only {n['quiet_reports']} report came in near Hyderabad, and then {n['burst_reports']} came in within {n['burst_seconds']} seconds.")}"""


def model_section(n):
    return f"""<h2>The trained model</h2>
<p>A trained model is a program that learns its own rule from examples. One took the place of the miss check, and both ways ran on the same closed days.</p>
<p>It caught more small fakes: {n['new_small']} of 100 jumps of {n['small_km']} km, where the three checks caught {n['old_small']}. It also gave more wrong alarms, {n['new_rate']} in 1,000 normal flights against {n['old_rate']}, and got {n['new_airport_days']} airport days right where the checks got {n['old_airport_days']}.</p>
<p>The model isn't used. By my rule from before the training it must reach every mark on the practice days, and there it got only {n['new_airport_days_practice']} airport days right.</p>"""


def limits_section():
    return f"""<h2>What this project can't do</h2>
<ul>
<li>The GPS height shows no real event on the closed days, so the test doesn't show that the method finds a new one.</li>
<li>The method can't tell a late report from a wrong position. That is why one mark failed.</li>
<li>Many small fakes stay unseen, and so may a plane that is already wrong in its first report.</li>
<li>It covers only the area up to {NEAR_KM} km around six airports, and only planes whose messages a volunteer received.</li>
<li>The data doesn't show who sent a fake signal or from where.</li>
<li>The map knows only big jumps. When a plane comes back with a smaller jump, it stays magenta although it may be right again.</li>
</ul>"""


def sources_section():
    return f"""<h2>Sources</h2>
<ul>
<li>Flight data: contains information from the daily archives of <a href="https://github.com/adsblol">adsb.lol</a>, which are made available under the <a href="https://opendatacommons.org/licenses/odbl/1-0/">Open Database License (ODbL) 1.0</a>. The tables made from it have the same licence.</li>
<li>Town names: <a href="https://www.geonames.org">GeoNames</a>, <a href="https://creativecommons.org/licenses/by/4.0/">CC BY 4.0</a>.</li>
<li>Crews reported wrong GPS data near Delhi airport in the same week: <a href="https://ops.group/blog/delhi-gps-interference-new-pilot-reporting-procedure/">OPSGROUP</a>.</li>
<li>The aviation minister told parliament about fake GPS signals near Delhi airport: <a href="https://www.newsonair.gov.in/civil-aviation-minister-informs-rajya-sabha-of-gps-spoofing-near-igi-airport-dgca-issues-sop">All India Radio</a>. The report names no dates.</li>
<li>Many flights at Delhi airport were late right after that week (<a href="https://www.businesstoday.in/india/story/over-800-flights-delayed-at-delhi-airport-as-atc-system-glitch-cripples-operations-501329-2025-11-08">Business Today</a>). The government names a fault in the system for flight plans as the cause, in <a href="https://www.pib.gov.in/PressReleasePage.aspx?PRID=2187630">a first</a> and <a href="https://www.pib.gov.in/PressReleasePage.aspx?PRID=2187933">a second</a> release.</li>
<li>The code, the pass marks and the tables behind every number: <a href="{REPO}">the repo on GitHub</a>.</li>
</ul>"""


def whole_text(n, marks, charts):
    """all sections in their order. charts has the drawing for each name"""
    return "\n".join([
        intro(), map_section(n, charts["moving"], charts["still"]), jump_section(n, charts["jumps"]), size_section(n, charts["sizes"]),
        opinion_section(n, charts["opinion"]), fair_section(n, marks), late_section(n, charts["late"]), model_section(n), limits_section(), sources_section()])
