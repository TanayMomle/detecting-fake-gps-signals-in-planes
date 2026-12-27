"""Finds out which of the 11 numbers the model needs: mixes up one number at a time and counts the catches that get lost."""
from clock_error import is_clock_error
from features import pair_numbers
from miss_check import miss_table
from model import ask
from training_fakes import fake_pairs


def lost_catches(models, limit, copies, rng):
    """how many made fakes the model catches, and for each number how many of these catches are gone after mixing it up

    Each pair gets the number of a random other pair of the same flights. Only alarms on the fake pairs count here,
    because a mixed-up number can also give an alarm on a normal pair.
    """
    numbers = pair_numbers(copies)
    judged = fake_pairs(copies) & ~is_clock_error(miss_table(copies))
    judged = judged[numbers.index]
    flight = copies.flight[judged.index[judged]]

    def caught(numbers):
        return flight[ask(models, numbers[judged]).average > limit].nunique()

    before = caught(numbers)
    return before, {name: before - caught(numbers.assign(**{name: rng.permutation(numbers[name])})) for name in numbers}
