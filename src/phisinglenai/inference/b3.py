"""F07 CatBoost binary classifier with frozen Platt calibration."""
import numpy as np
from catboost import CatBoostClassifier
from scipy.special import expit, logit

from phisinglenai.features.schema import NAMES


class B3:
    def __init__(self, model):
        self.model = model

    @classmethod
    def load(cls, blob):
        model = CatBoostClassifier()
        model.load_model(blob=blob, format="cbm")
        if (not np.array_equal(model.classes_, [0, 1]) or not 0 < model.tree_count_ <= 4096
                or model.feature_names_ != list(map(str, range(len(NAMES))))
                or model.get_cat_feature_indices() or model.get_text_feature_indices()
                or model.get_embedding_feature_indices()):
            raise ValueError("Expected binary CatBoost F07")
        return cls(model)

    def raw(self, numeric):
        return float(self.model.predict_proba(numeric[None, :], thread_count=1)[0, 1])

    def score(self, url, numeric, calibration):
        raw = np.clip(self.raw(numeric), 1e-7, 1 - 1e-7)
        return float(expit(calibration.slope * logit(raw) + calibration.intercept))
