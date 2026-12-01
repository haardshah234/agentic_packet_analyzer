import time
from logger.colors import *

def time_log(base_fn):
    """
    Decorator that measures and logs the execution time of a function.

    Wraps the supplied function with timing logic. Prints a starting
    message, records the execution start and end timestamps, calculates
    the elapsed time, and prints the execution duration.

    Args:
        base_fn (Callable): Function whose execution time is to be measured.

    Returns:
        Callable: A wrapped function that executes base_fn, logs its
            execution time, and returns its original result.

    Side Effects:
        - Prints function execution start and stop messages.
        - Prints the total execution time in seconds.

    Notes:
        - Uses time.time() to measure elapsed wall-clock time.
        - Passes positional arguments to the original function.
        - Returns the original function's return value.
        - Exceptions raised by the original function are not caught.
          Consequently, the stopping message and execution time are
          not printed if the wrapped function raises an exception.
    """
    def timed_fn(*args):
        print(f"{yellow}Function: {base_fn.__name__} starting...{reset}")
        start_time = time.time()
        data = base_fn(*args)
        end_time = time.time()
        print(f"{yellow}Function: {base_fn.__name__} stopping...")
        print(f"{blue}Execution Time = {end_time - start_time} seconds.{reset}\n\n")
        return data
    return timed_fn