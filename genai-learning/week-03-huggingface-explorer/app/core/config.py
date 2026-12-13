"""Central application configuration."""

import os

APP_NAME = "Pretrained Model Explorer"
APP_VERSION = "0.1.0"
API_PREFIX = "/api/v1"

# Keep inference on CPU to avoid requiring CUDA or a dedicated GPU.
MODEL_DEVICE = -1

# Configurable through environment variables.
MODEL_CACHE_DIR = os.getenv("HF_HOME")

# Maximum input size accepted by the API.
MAX_TEXT_LENGTH = 5_000
DEFAULT_MAX_NEW_TOKENS = 64
MAX_NEW_TOKENS = 256
