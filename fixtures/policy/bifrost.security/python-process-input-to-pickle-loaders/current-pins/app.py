import os
import sys

import joblib
import numpy as np
import pandas as pd
from joblib import load

BUNDLED_MODEL = "models/classifier.joblib"


def model_from_argv():
    path = sys.argv[1]
    return joblib.load(path)


def model_from_env():
    path = os.environ["MODEL_PATH"]
    return load(path)


def frame_from_argv():
    path = sys.argv[2]
    return pd.read_pickle(path)


def array_allow_pickle():
    path = os.environ["ARRAY_PATH"]
    return np.load(path, allow_pickle=True)


def array_positional_allow_pickle():
    path = sys.argv[3]
    return np.load(path, None, True)


def array_default():
    path = sys.argv[4]
    return np.load(path)


def bundled_model():
    return joblib.load(BUNDLED_MODEL)


def bundled_frame():
    return pd.read_pickle("data/frame.pkl")


def array_no_pickle():
    path = sys.argv[5]
    return np.load(path, allow_pickle=False)


def array_positional_no_pickle():
    path = sys.argv[6]
    return np.load(path, None, False)


def array_mmap_only():
    path = sys.argv[7]
    return np.load(path, "r", allow_pickle=False)


def array_flag_off():
    path = sys.argv[8]
    enabled = False
    return np.load(path, allow_pickle=enabled)
