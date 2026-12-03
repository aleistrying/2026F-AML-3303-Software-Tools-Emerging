import os
import sys

sys.path.insert(0, os.path.join(os.path.dirname(__file__), ".."))

from trainmodel import train  # noqa: E402


def test_model_accuracy_is_good_enough():
    # The CI "quality gate": a push that makes the model worse fails the build.
    assert train() >= 0.90
