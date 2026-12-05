from src.voiceguard.verification.authorization_detector import AuthorizationContextDetector
from src.voiceguard.verification.detectors import PatternDetector
from src.voiceguard.verification.contextual_detector import ContextualPatternDetector


class DetectorRegistry:

    def __init__(self):

        self._detectors = {
            "pattern": PatternDetector(),
            "contextual_pattern": ContextualPatternDetector(),
            "authorization_context": AuthorizationContextDetector()
        }

    def get_detector(self, detector_name):

        detector = self._detectors.get(detector_name)

        if detector is None:
            raise ValueError(
                f"Unknown detector type: {detector_name}"
            )

        return detector

    def register(self, name, detector):

        if name in self._detectors:
            raise ValueError(
                f"Detector already registered: {name}"
            )

        self._detectors[name] = detector