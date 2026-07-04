import random

from shared.enums import RetryStrategy


def compute_retry_delay_seconds(
    strategy: RetryStrategy,
    attempt_number: int,
    base_delay_seconds: int,
    max_delay_seconds: int,
    jitter: bool = False,
) -> int:
    """Delay before the given attempt is retried.

    `attempt_number` is 1-indexed: the delay returned is how long to wait
    after attempt N fails before attempt N+1 is eligible to run.
    """
    if attempt_number < 1:
        raise ValueError("attempt_number must be >= 1")

    if strategy == RetryStrategy.FIXED:
        delay = base_delay_seconds
    elif strategy == RetryStrategy.LINEAR:
        delay = base_delay_seconds * attempt_number
    elif strategy == RetryStrategy.EXPONENTIAL:
        delay = base_delay_seconds * (2 ** (attempt_number - 1))
    else:
        raise ValueError(f"Unknown retry strategy: {strategy}")

    delay = min(delay, max_delay_seconds)

    if jitter:
        # Full jitter (AWS-style): uniform random in [0, delay] to avoid
        # thundering-herd retries when many jobs fail at once.
        delay = random.uniform(0, delay)

    return max(0, round(delay))


def should_dead_letter(attempt_number: int, max_retries: int) -> bool:
    """True once a job has exhausted its configured retry budget.

    `max_retries` is the number of retries *after* the first attempt, so a
    job is dead-lettered once `attempt_number > max_retries + 1`.
    """
    return attempt_number > max_retries + 1
