"""PAM nearest shrunken-centroid classification with pooled variance stabilization."""
import numpy as np

from core.errors import DomainError
from domain.examples import FEATURES, GROUPS

SHRINK = 0.7


def values(row):
    return [float(row[name]) for name in FEATURES]


def group(reference, target):
    size = len(reference)
    samples = [np.asarray([values(row) for row in reference if row["category"] == category])
               for category in GROUPS]
    if any(len(sample) < 2 for sample in samples):
        raise DomainError(409, "Board calibration requires two reference hangs in all three groups")
    center = np.concatenate(samples).mean(axis=0)
    means = np.stack([group.mean(axis=0) for group in samples])
    pooled = np.sqrt(sum(((rows - mu)**2).sum(axis=0) for rows, mu in zip(samples, means)) / (size - len(GROUPS)))
    stable = pooled + max(float(np.median(pooled)), 0.02)
    factors = np.sqrt(np.array([1 / len(rows) - 1 / size for rows in samples]))[:, None]
    widths = factors * stable
    standardized = (means - center) / widths
    shrunk = np.sign(standardized) * np.maximum(np.abs(standardized) - SHRINK, 0)
    centroids = center + shrunk * widths
    distances = (((centroids - values(target)) / stable)**2).sum(axis=1)
    scores = np.exp(-0.5 * (distances - distances.min())) * np.array([len(rows) / size for rows in samples])
    selected = int(np.argmax(scores))
    overview = {name: dict(zip(FEATURES, data.round(5).tolist())) for name, data in zip(GROUPS, centroids)}
    return GROUPS[selected], float(scores[selected] / scores.sum()), overview
