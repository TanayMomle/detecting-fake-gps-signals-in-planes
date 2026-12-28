import ast
import re
from pathlib import Path

import pytest

from page_numbers import all_numbers, read
from page_text import whole_text

CHARTS = "moving", "still", "jumps", "sizes", "opinion", "late"
# the units of the numbers, the names of the licences and the third mark, which the text points at
TYPED = "of 100", "in 1,000", "ODbL) 1.0", "CC BY 4.0", "Mark 3 "


@pytest.fixture(scope="module")
def text():
    return whole_text(all_numbers(), read("fair_test/marks"), dict.fromkeys(CHARTS, ""))


def test_no_number_is_typed_by_hand():
    tree = ast.parse(Path("src/page_text.py").read_text(encoding="utf-8"))
    typed = []
    for node in ast.walk(tree):
        if isinstance(node, ast.JoinedStr):
            typed.append("".join(part.value if isinstance(part, ast.Constant) else "" for part in node.values))
        elif isinstance(node, ast.Constant) and isinstance(node.value, str):
            typed.append(node.value)
    left = " ".join(re.sub(r"<[^<>]*>|https://\S+|n\['\w+'\]", " ", words) for words in typed)
    for known in TYPED:
        left = left.replace(known, " ")
    assert re.findall(r".{0,20}\d.{0,20}", left) == []


def test_every_chart_has_one_sentence_and_a_text_for_blind_readers(text):
    captions = re.findall(r"<figcaption>(.*?)</figcaption>", text)
    assert len(captions) == len(CHARTS)
    # a full stop with a space behind it would start a second sentence
    assert all(caption.endswith(".") and ". " not in caption for caption in captions)
    assert len(re.findall(r'role="(?:img|group)" aria-label="[^"]{60,}"', text)) == len(CHARTS)


def test_the_table_says_the_same_as_the_result_file(text):
    rows = [re.findall(r"<t[hd][^>]*>(.*?)</t[hd]>", row) for row in re.findall(r"<tr>(.*?)</tr>", text)][1:]
    marks = read("fair_test/marks")
    assert [row[0] for row in rows] == marks.mark.tolist()
    assert [row[2] for row in rows] == marks.old_way_practice.tolist()
    assert [row[3].split("<br>")[0] for row in rows] == marks.old_way_fair.tolist()
    assert [row[4] for row in rows] == ["passed", "passed", "passed", "failed"]
    # the rate with all flights stands next to mark 3
    assert rows[2][3] == "1.34<br>12.21 with all flights"


def test_the_sections_stand_in_their_order(text):
    assert re.findall(r"<h2>(.*?)</h2>", text) == [
        "The busiest hour near Delhi", "Planes with a big jump on each day", "How big a fake has to be", "A second opinion", "Result of the fair test",
        "Why one mark failed", "The trained model", "What this project can't do", "Sources"]


def test_the_two_counts_of_the_map_are_on_the_page(text):
    assert "caught 33 planes near Delhi airport" in text
    assert "18 of these are among the 33 caught planes" in text


def test_the_page_says_that_a_dark_plane_can_be_wrong(text):
    assert "A dark plane can also be wrong" in text
