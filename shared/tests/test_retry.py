import pytest

from shared.enums import RetryStrategy
from shared.retry import compute_retry_delay_seconds, should_dead_letter


@pytest.mark.parametrize(
    "attempt_number,expected",
    [(1, 10), (2, 10), (5, 10)],
)
def test_fixed_strategy_never_changes(attempt_number, expected):
    assert compute_retry_delay_seconds(RetryStrategy.FIXED, attempt_number, 10, 3600) == expected


@pytest.mark.parametrize(
    "attempt_number,expected",
    [(1, 10), (2, 20), (3, 30)],
)
def test_linear_strategy_scales_with_attempt(attempt_number, expected):
    assert compute_retry_delay_seconds(RetryStrategy.LINEAR, attempt_number, 10, 3600) == expected


@pytest.mark.parametrize(
    "attempt_number,expected",
    [(1, 10), (2, 20), (3, 40), (4, 80)],
)
def test_exponential_strategy_doubles_each_attempt(attempt_number, expected):
    assert compute_retry_delay_seconds(RetryStrategy.EXPONENTIAL, attempt_number, 10, 3600) == expected


def test_delay_is_capped_at_max_delay_seconds():
    assert compute_retry_delay_seconds(RetryStrategy.EXPONENTIAL, 20, 10, 3600) == 3600


def test_jitter_stays_within_bounds():
    for _ in range(50):
        delay = compute_retry_delay_seconds(RetryStrategy.EXPONENTIAL, 3, 10, 3600, jitter=True)
        assert 0 <= delay <= 40


def test_attempt_number_must_be_positive():
    with pytest.raises(ValueError):
        compute_retry_delay_seconds(RetryStrategy.FIXED, 0, 10, 3600)


@pytest.mark.parametrize(
    "attempt_number,max_retries,expected",
    [(1, 3, False), (4, 3, False), (5, 3, True), (10, 3, True)],
)
def test_should_dead_letter(attempt_number, max_retries, expected):
    assert should_dead_letter(attempt_number, max_retries) is expected
