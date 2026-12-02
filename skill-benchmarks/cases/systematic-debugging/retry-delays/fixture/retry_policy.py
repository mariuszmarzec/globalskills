def retry_delays(retry_count, initial_delay):
    """Return exponential-backoff delays for retries after the first attempt."""
    return [initial_delay * (2 ** index) for index in range(max(0, retry_count - 1))]
