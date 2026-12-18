import sys

import fake_mt5
import pytest

# Must happen before any src module is imported: mt5_read imports MetaTrader5.
sys.modules["MetaTrader5"] = fake_mt5


@pytest.fixture
def mt5():
    fake_mt5.reset()
    return fake_mt5
