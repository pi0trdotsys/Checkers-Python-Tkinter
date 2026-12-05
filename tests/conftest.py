"""Atrapa TensorFlow: ai.py importuje go na poziomie modułu, a testy sprawdzają tylko logikę planszy."""

import sys
import types


class _FakeModel:
    def compile(self, *args, **kwargs):
        pass

    def fit(self, *args, **kwargs):
        pass

    def save(self, *args, **kwargs):
        pass


def _install_fake_tensorflow():
    tf = types.ModuleType("tensorflow")
    keras = types.ModuleType("tensorflow.keras")
    models = types.ModuleType("tensorflow.keras.models")
    layers = types.ModuleType("tensorflow.keras.layers")
    models.Sequential = lambda layer_list=None: _FakeModel()
    models.load_model = lambda path: _FakeModel()
    layers.Dense = lambda *args, **kwargs: None
    layers.Input = lambda *args, **kwargs: None
    tf.keras, keras.models, keras.layers = keras, models, layers
    sys.modules.update(
        {
            "tensorflow": tf,
            "tensorflow.keras": keras,
            "tensorflow.keras.models": models,
            "tensorflow.keras.layers": layers,
        }
    )


try:
    import tensorflow  # noqa: F401  (prawdziwy TF, jeśli jest zainstalowany)
except ImportError:
    _install_fake_tensorflow()
