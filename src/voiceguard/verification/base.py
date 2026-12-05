import re
from abc import ABC, abstractmethod


def remove_quoted_text(message):
    """Remove common quoted spans before policy matching."""

    message = re.sub(r'"[^"\n]*"', ' ', message)
    message = re.sub(r'“[^”\n]*”', ' ', message)

    return message


class BaseDetector(ABC):

    @abstractmethod
    def detect(self, conversation, policy):
        pass