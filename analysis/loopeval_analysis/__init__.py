"""loopeval_analysis — reusable Python primitives for digging into LoopEval datasets.

Everything in here takes paths/options as arguments. No hardcoded hosts, no
hardcoded windows. Specific analyses live in per-experiment runs/ directories
and call into this package.
"""

from .glucose import (
    load_glucose_cache,
    load_doses_cache,
    daily_outcomes,
    daily_tdd,
    basal_delivery_timeline,
    DailyOutcomes,
    find_therapy_cache,
    scheduled_basal_profile,
    scheduled_basal_at,
    effective_delivery_rate,
)
from . import ice_sim
from . import plotting

__all__ = [
    "load_glucose_cache",
    "load_doses_cache",
    "daily_outcomes",
    "daily_tdd",
    "basal_delivery_timeline",
    "DailyOutcomes",
    "find_therapy_cache",
    "scheduled_basal_profile",
    "scheduled_basal_at",
    "effective_delivery_rate",
    "ice_sim",
    "plotting",
]
