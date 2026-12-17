"""Test for the Rust module mandel_rs"""

import numpy as np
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
        (1.0, 0.0, 3),  # c = 1
        (2.0, 0.0, 2),  # c = 2
        (0.5, 0.0, 5),  # c = 0.5
        (-1.0, 0.0, 100),  # c = -1
        (0.0, 1.0, 100),  # c = i
    ],
)
def test_escape_count(cx, cy, expected):
    assert mandel_rs.escape_count(cx, cy, 100) == expected


EXPECTED_4X3 = [
    [3, 3, 6, 5],
    [100, 100, 100, 100],
    [3, 3, 6, 5],
]


@pytest.mark.parametrize(
    "image_func",
    [
        mandel_rs.image_counts,
        mandel_rs.image_counts_array,
        mandel_rs.image_counts_parallel,
    ],
    ids=["lists", "array", "parallel"],
)
def test_image_4x3(image_func):
    counts = image_func(4, 3, -2.0, 0.5, -1.2, 1.2, 100)
    assert np.array_equal(counts, EXPECTED_4X3)


@pytest.mark.parametrize(
    "image_func",
    [
        mandel_rs.image_counts_array,
        mandel_rs.image_counts_parallel,
    ],
    ids=["array", "parallel"],
)
def test_array_shape_and_type(image_func):
    counts = image_func(4, 3, -2.0, 0.5, -1.2, 1.2, 100)
    assert counts.shape == (3, 4)
    assert counts.dtype == np.uint32
