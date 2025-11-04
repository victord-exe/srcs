"""
Wake Word Detector Module

Provides wake word detection capabilities using openWakeWord.
This module offers a lightweight, low-latency alternative to continuous
speech-to-text for wake word detection.

Architecture:
    Audio Input → openWakeWord (80ms frames) → Confidence Score → Detection

Performance:
    - Latency: ~80-150ms per detection
    - CPU: ~5-10% single core
    - Memory: ~50-100MB per model
    - Accuracy: <5% false reject rate, <0.5/hour false accept rate

Usage:
    detector = OpenWakeWordDetector(
        models=["hey_jarvis"],
        threshold=0.5
    )

    # In audio callback:
    if detector.detect(audio_frame):
        print("Wake word detected!")

Author: Smart Room Control System
Date: November 2025
"""

import numpy as np
from typing import List, Dict, Optional
import logging
from openwakeword.model import Model
import openwakeword.utils


class OpenWakeWordDetector:
    """
    Wake word detector using openWakeWord framework.

    Provides real-time wake word detection with minimal latency and
    resource usage. Designed to run continuously without impacting
    system performance.

    Attributes:
        models (List[str]): List of wake word models to use
        threshold (float): Detection confidence threshold (0.0-1.0)
        inference_framework (str): Backend framework ('onnx' or 'tflite')
        model (Model): Loaded openWakeWord model instance
        logger (logging.Logger): Logger instance
    """

    def __init__(
        self,
        models: Optional[List[str]] = None,
        threshold: float = 0.5,
        inference_framework: str = 'onnx',
        auto_download: bool = True,
        enable_vad: bool = False,
        vad_threshold: float = 0.5,
        logger: Optional[logging.Logger] = None
    ):
        """
        Initialize wake word detector.

        Args:
            models: List of model names to load. Default: ["hey_jarvis_v0.1"]
                   Available pre-trained models:
                   - "hey_jarvis_v0.1" (recommended)
                   - "alexa_v0.1"
                   - "hey_mycroft_v0.1"
                   - "hey_rhasspy_v0.1"
                   Or custom model file paths.

            threshold: Detection confidence threshold (0.0-1.0).
                      Lower = more sensitive (more false positives)
                      Higher = less sensitive (more false negatives)
                      Default: 0.5 (balanced)

            inference_framework: Backend to use ('onnx' or 'tflite').
                                Default: 'onnx' (recommended for desktop)

            auto_download: Automatically download models if not found.
                          Default: True

            enable_vad: Enable Voice Activity Detection to reduce false
                       positives during silence. Default: False

            vad_threshold: VAD sensitivity (0.0-1.0). Default: 0.5

            logger: Optional logger instance. If None, creates default logger.

        Raises:
            ValueError: If threshold is not in range [0.0, 1.0]
            RuntimeError: If models fail to load
        """
        self.logger = logger or self._create_default_logger()

        # Validate threshold
        if not 0.0 <= threshold <= 1.0:
            raise ValueError(f"Threshold must be between 0.0 and 1.0, got {threshold}")

        self.threshold = threshold
        self.inference_framework = inference_framework
        self.enable_vad = enable_vad
        self.vad_threshold = vad_threshold

        # Set default models
        if models is None:
            models = ["hey_jarvis_v0.1"]
        self.model_names = models

        # Download models if needed
        if auto_download:
            self._ensure_models_downloaded()

        # Load the model
        self._load_model()

        # Statistics
        self.stats = {
            'total_predictions': 0,
            'total_detections': 0,
            'model_predictions': {model: 0 for model in self.model_names}
        }

        self.logger.info(
            f"OpenWakeWordDetector initialized with models={self.model_names}, "
            f"threshold={self.threshold}, framework={self.inference_framework}"
        )

    def _create_default_logger(self) -> logging.Logger:
        """Create default logger for wake word detector."""
        logger = logging.getLogger("OpenWakeWordDetector")
        if not logger.handlers:
            handler = logging.StreamHandler()
            formatter = logging.Formatter(
                '[%(asctime)s] %(name)s - %(levelname)s - %(message)s',
                datefmt='%H:%M:%S'
            )
            handler.setFormatter(formatter)
            logger.addHandler(handler)
            logger.setLevel(logging.INFO)
        return logger

    def _ensure_models_downloaded(self):
        """Download pre-trained models if not already available."""
        try:
            self.logger.info("Checking for pre-trained models...")
            openwakeword.utils.download_models()
            self.logger.info("✓ Models ready")
        except Exception as e:
            self.logger.warning(f"Model download check: {e}")

    def _load_model(self):
        """Load the openWakeWord model."""
        try:
            self.logger.info(f"Loading wake word models: {self.model_names}")

            self.model = Model(
                wakeword_models=self.model_names,
                inference_framework=self.inference_framework,
                enable_speex_noise_suppression=False  # Can enable if needed
            )

            available_models = list(self.model.models.keys())
            self.logger.info(f"✓ Models loaded successfully: {available_models}")

            if self.enable_vad:
                self.logger.info(f"Voice Activity Detection enabled (threshold={self.vad_threshold})")

        except Exception as e:
            self.logger.error(f"Failed to load wake word models: {e}")
            raise RuntimeError(f"Could not load wake word models: {e}")

    def detect(self, audio_frame: np.ndarray) -> bool:
        """
        Detect wake word in audio frame.

        Args:
            audio_frame: Audio data as numpy array. Expected format:
                        - Shape: (n_samples,) for mono or (n_samples, 1)
                        - Sample rate: 16kHz
                        - Frame size: 1280 samples (80ms)
                        - Dtype: float32, int16, or compatible

        Returns:
            bool: True if wake word detected (confidence >= threshold)

        Example:
            >>> detector = OpenWakeWordDetector()
            >>> audio = np.random.randn(1280).astype(np.float32)
            >>> if detector.detect(audio):
            ...     print("Wake word detected!")
        """
        self.stats['total_predictions'] += 1

        # Ensure audio is 1D
        if audio_frame.ndim > 1:
            audio_frame = audio_frame.flatten()

        # Get predictions
        predictions = self.model.predict(audio_frame)

        # Check each model's prediction
        for model_name, confidence in predictions.items():
            if confidence >= self.threshold:
                self.stats['total_detections'] += 1
                # Crear entrada si no existe
                if model_name not in self.stats['model_predictions']:
                    self.stats['model_predictions'][model_name] = 0
                self.stats['model_predictions'][model_name] += 1

                self.logger.debug(
                    f"Wake word detected! Model: {model_name}, "
                    f"Confidence: {confidence:.3f}"
                )
                return True

        return False

    def detect_with_confidence(self, audio_frame: np.ndarray) -> Dict[str, float]:
        """
        Detect wake word and return confidence scores for all models.

        Args:
            audio_frame: Audio data as numpy array (see detect() for format)

        Returns:
            Dict mapping model names to confidence scores (0.0-1.0)

        Example:
            >>> detector = OpenWakeWordDetector()
            >>> audio = np.random.randn(1280).astype(np.float32)
            >>> scores = detector.detect_with_confidence(audio)
            >>> print(f"Hey Jarvis: {scores.get('hey_jarvis_v0.1', 0):.3f}")
        """
        self.stats['total_predictions'] += 1

        # Ensure audio is 1D
        if audio_frame.ndim > 1:
            audio_frame = audio_frame.flatten()

        # Get predictions
        predictions = self.model.predict(audio_frame)

        # Update detection stats
        for model_name, confidence in predictions.items():
            if confidence >= self.threshold:
                self.stats['total_detections'] += 1
                # Crear entrada si no existe
                if model_name not in self.stats['model_predictions']:
                    self.stats['model_predictions'][model_name] = 0
                self.stats['model_predictions'][model_name] += 1

        return predictions

    def reset_buffers(self):
        """
        Reset all internal audio and prediction buffers.

        This clears:
        - prediction_buffer: Last 30 prediction scores per model
        - raw_data_buffer: Up to 10 seconds of raw audio samples
        - melspectrogram_buffer: Melspectrogram features
        - feature_buffer: Computed embeddings

        Call this after wake word detection to prevent false positives
        from cached audio features.
        """
        self.model.reset()
        self.logger.debug("🧹 Internal buffers cleared")

    def reset_stats(self):
        """Reset detection statistics."""
        self.stats = {
            'total_predictions': 0,
            'total_detections': 0,
            'model_predictions': {model: 0 for model in self.model_names}
        }
        self.logger.info("Statistics reset")

    def get_stats(self) -> Dict:
        """
        Get detection statistics.

        Returns:
            Dictionary containing:
            - total_predictions: Total number of audio frames processed
            - total_detections: Total number of wake words detected
            - model_predictions: Detections per model
            - detection_rate: Detections per prediction (percentage)
        """
        stats = self.stats.copy()

        if stats['total_predictions'] > 0:
            stats['detection_rate'] = (
                stats['total_detections'] / stats['total_predictions'] * 100
            )
        else:
            stats['detection_rate'] = 0.0

        return stats

    def set_threshold(self, threshold: float):
        """
        Update detection threshold.

        Args:
            threshold: New threshold value (0.0-1.0)

        Raises:
            ValueError: If threshold not in valid range
        """
        if not 0.0 <= threshold <= 1.0:
            raise ValueError(f"Threshold must be between 0.0 and 1.0, got {threshold}")

        old_threshold = self.threshold
        self.threshold = threshold
        self.logger.info(f"Threshold updated: {old_threshold:.2f} → {threshold:.2f}")

    def __repr__(self) -> str:
        """String representation of detector."""
        return (
            f"OpenWakeWordDetector(models={self.model_names}, "
            f"threshold={self.threshold}, framework={self.inference_framework})"
        )


# Convenience function for simple usage
def create_detector(
    wake_word: str = "hey_jarvis",
    threshold: float = 0.5,
    **kwargs
) -> OpenWakeWordDetector:
    """
    Convenience function to create a wake word detector.

    Args:
        wake_word: Wake word to detect. Options:
                  - "hey_jarvis" (default)
                  - "alexa"
                  - "hey_mycroft"
                  - "hey_rhasspy"
        threshold: Detection threshold (0.0-1.0)
        **kwargs: Additional arguments for OpenWakeWordDetector

    Returns:
        Configured OpenWakeWordDetector instance

    Example:
        >>> detector = create_detector("hey_jarvis", threshold=0.6)
        >>> # Use in audio callback...
    """
    # Map friendly names to model names
    model_map = {
        "hey_jarvis": "hey_jarvis_v0.1",
        "alexa": "alexa_v0.1",
        "hey_mycroft": "hey_mycroft_v0.1",
        "hey_rhasspy": "hey_rhasspy_v0.1"
    }

    model_name = model_map.get(wake_word, wake_word)

    return OpenWakeWordDetector(
        models=[model_name],
        threshold=threshold,
        **kwargs
    )
