"""Set stub detector before any app imports so tests run without transformers."""
import os
os.environ["USE_STUB_DETECTOR"] = "true"
