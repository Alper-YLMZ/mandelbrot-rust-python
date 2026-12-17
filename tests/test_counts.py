"""Test for the Rust module mandel_rs"""

import pytest

import mandel_rs


# z=0, c=1: one step gives z=0*0+1=1
def test_step_with_c_1():
    assert mandel_rs.step(0.0, 0.0, 1.0, 0.0) == (1.0, 0.0)


def test_step_i_times_i():
    # z=i, c=0: z*z=i*i=-1
    assert mandel_rs.step(0.0, 1.0, 0.0, 0.0) == (-1.0, 0.0)


@pytest.mark.parametrize(
    "cx, cy, expected",
    [
        (1.0, 0.0, 3),    # c = 1
        (2.0, 0.0, 2),    # c = 2
        (0.5, 0.0, 5),    # c = 0.5
        (-1.0, 0.0, 100), # c = -1
        (0.0, 1.0, 100),  # c = i
    ],
)
def test_escape_count(cx, cy, expected):
    assert mandel_rs.escape_count(cx, cy, 100) == expected
