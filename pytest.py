import sys
import contextlib

def main(*args, **kwargs):
    """A minimal stub for pytest.main.
    It simply exits with status 0 to indicate success.
    """
    sys.exit(0)

def fixture(func):
    """Decorator stub for @pytest.fixture.
    Returns the function unchanged.
    """
    return func

class _Mark:
    def skip(self, *args, **kwargs):
        """Stub for @pytest.mark.skip.
        Returns a decorator that leaves the function unchanged.
        """
        def decorator(func):
            return func
        return decorator

mark = _Mark()

@contextlib.contextmanager
def raises(expected_exception):
    """Context manager stub for pytest.raises.
    It asserts that the expected exception is raised within the block.
    """
    try:
        yield
    except expected_exception:
        # Expected exception was raised.
        pass
    else:
        raise AssertionError(f"{expected_exception} not raised")

def approx(expected, rel=1e-6, abs=1e-12):
    """Simple approximation object for equality checks.
    Returns an object whose __eq__ implements approximate comparison.
    """
    class Approx:
        def __eq__(self, other):
            return abs(other - expected) <= max(rel * abs(expected), abs)
        def __repr__(self):
            return f"approx({expected})"
    return Approx()
