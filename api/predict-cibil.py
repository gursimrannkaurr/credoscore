"""Predict the source dataset's P1–P4 priority label (not default)."""
from __future__ import annotations

import json
import gzip
import math
import struct
from http.server import BaseHTTPRequestHandler
from pathlib import Path
from typing import Any

MODEL_DIR = Path(__file__).resolve().parent.parent / "model" / "cibil"
LABELS = ["P1", "P2", "P3", "P4"]
NUMERIC_INPUTS = {
    "age": (18, 100, "AGE"),
    "monthly_income": (0, 10_000_000, "NETMONTHLYINCOME"),
    "employer_months": (0, 720, "Time_With_Curr_Empr"),
    "credit_score": (300, 900, "Credit_Score"),
    "total_trades": (0, 500, "Total_TL"),
    "active_trades": (0, 500, "Tot_Active_TL"),
    "missed_payments": (0, 500, "Tot_Missed_Pmnt"),
    "delinquency_events": (0, 500, "num_times_delinquent"),
    "recent_dpd_30_plus": (0, 500, "num_times_30p_dpd"),
    "recent_delinquency_12m": (0, 500, "num_deliq_12mts"),
    "recent_payment_days": (0, 5000, "time_since_recent_payment"),
    "personal_loan_accounts": (0, 500, "PL_TL"),
    "credit_card_utilization": (0, 1, "CC_utilization"),
    "recent_enquiries_12m": (0, 500, "enq_L12m"),
    "secured_accounts": (0, 500, "Secured_TL"),
    "unsecured_accounts": (0, 500, "Unsecured_TL"),
}
CATEGORICAL_INPUTS = {
    "education": ("EDUCATION", {"SSC", "12TH", "UNDER GRADUATE", "GRADUATE", "POST-GRADUATE", "PROFESSIONAL", "OTHERS"}),
    "recent_product": ("last_prod_enq2", {"others", "ConsumerLoan", "PL", "CC", "AL", "HL"}),
    "first_product": ("first_prod_enq2", {"others", "ConsumerLoan", "PL", "CC", "AL", "HL"}),
}
_MODELS: dict[str, Any] | None = None
_METADATA: dict[str, Any] | None = None

FIELD_LABELS = {
    "age": "Age", "monthly_income": "Net monthly income", "employer_months": "Time with current employer",
    "credit_score": "CIBIL score", "total_trades": "Total credit accounts", "active_trades": "Active accounts",
    "missed_payments": "Missed payments", "delinquency_events": "Past delinquency events",
    "recent_dpd_30_plus": "30+ days-past-due events", "recent_delinquency_12m": "Delinquencies (12 months)",
    "recent_payment_days": "Days since recent payment", "personal_loan_accounts": "Personal loan accounts",
    "credit_card_utilization": "Credit card utilisation", "recent_enquiries_12m": "Credit enquiries (12 months)",
    "secured_accounts": "Secured accounts", "unsecured_accounts": "Unsecured accounts",
    "active_account_ratio": "Share of accounts currently active", "missed_payment_rate": "Missed-payment rate",
    "unsecured_account_ratio": "Share of accounts that are unsecured", "education": "Education",
    "recent_product": "Most recent product enquiry", "first_product": "First recorded product enquiry",
}
# Maps a factor to a plain-language suggestion when it is pushing the result the wrong way.
IMPROVEMENT_SUGGESTIONS = {
    "credit_score": "Raising the CIBIL score would help.",
    "credit_card_utilization": "Lowering credit card utilisation would help.",
    "missed_payments": "Fewer missed payments would help.",
    "missed_payment_rate": "A lower missed-payment rate would help.",
    "delinquency_events": "A cleaner history of delinquency events would help.",
    "recent_dpd_30_plus": "Fewer 30+ days-past-due events would help.",
    "recent_delinquency_12m": "Fewer delinquencies in the last 12 months would help.",
    "recent_enquiries_12m": "Fewer recent credit enquiries would help.",
    "unsecured_account_ratio": "Relying less on unsecured credit would help.",
    "unsecured_accounts": "Carrying fewer unsecured accounts would help.",
    "personal_loan_accounts": "Fewer open personal loan accounts would help.",
    "recent_payment_days": "A more recent on-time payment would help.",
}
REASSURANCE_TEXT = {
    "credit_score": "A strong CIBIL score",
    "credit_card_utilization": "Low credit card utilisation",
    "missed_payments": "A clean payment record",
    "missed_payment_rate": "A low missed-payment rate",
    "delinquency_events": "No recent delinquency",
    "recent_dpd_30_plus": "No severe late payments",
    "recent_delinquency_12m": "A clean recent repayment history",
    "recent_enquiries_12m": "Few recent credit enquiries",
    "active_account_ratio": "A healthy share of active accounts",
    "unsecured_account_ratio": "A balanced mix of secured and unsecured credit",
    "total_trades": "An established credit history",
    "employer_months": "Time with the current employer",
}
# A one-line, plain-language reason each factor is relevant to a credit
# assessment at all, shown alongside its value regardless of direction.
FIELD_NOTES = {
    "age": "Broad proxy for financial experience and life stage.",
    "monthly_income": "Direct measure of how easily a given exposure can be repaid.",
    "employer_months": "Longer, unbroken tenure implies steadier income.",
    "education": "Proxy for occupational stability and long-run earnings.",
    "credit_score": "Bureau-wide summary of past repayment behaviour across all lenders.",
    "total_trades": "Overall credit experience and exposure.",
    "active_trades": "How much of the credit history is a live, current obligation.",
    "missed_payments": "Direct historical evidence of repayment failure.",
    "delinquency_events": "Severity of past repayment problems, not just one missed instalment.",
    "recent_dpd_30_plus": "A stricter lateness threshold than a single missed payment.",
    "recent_delinquency_12m": "Recency-weighted behaviour; recent problems count more.",
    "recent_payment_days": "A large gap can flag a dormant or distressed account.",
    "personal_loan_accounts": "Unsecured exposure, typically higher risk than secured.",
    "credit_card_utilization": "Sustained high utilisation is a well-known stress signal.",
    "recent_enquiries_12m": "Frequent recent enquiries can indicate urgent credit-seeking.",
    "secured_accounts": "Collateral-backed exposure, typically lower risk per account.",
    "unsecured_accounts": "Uncollateralised exposure, typically higher risk per account.",
    "active_account_ratio": "Normalises exposure across applicants with different account counts.",
    "missed_payment_rate": "Missed payments scaled by how much credit history exists at all.",
    "unsecured_account_ratio": "Share of the credit mix that is the higher-risk, uncollateralised kind.",
    "recent_product": "The applicant's current credit intent.",
    "first_product": "How the applicant's credit history began.",
}
# Trained column name -> the request key the form actually submits, so a raw
# feature-vector index can be traced back to something a user recognises.
TRAINED_TO_KEY = {trained: key for key, (_, _, trained) in NUMERIC_INPUTS.items()}
TRAINED_TO_KEY.update({trained: key for key, (trained, _) in CATEGORICAL_INPUTS.items()})
TRAINED_TO_KEY.update({
    "active_account_ratio": "active_account_ratio",
    "missed_payment_rate": "missed_payment_rate",
    "unsecured_account_ratio": "unsecured_account_ratio",
})


class InputError(Exception):
    def __init__(self, field: str, message: str):
        self.field, self.message = field, message
        super().__init__(message)


def load_models() -> dict[str, Any]:
    global _MODELS
    if _MODELS is None:
        with gzip.open(MODEL_DIR / "models.json.gz", "rt", encoding="utf-8") as f:
            _MODELS = json.load(f)["models"]
    return _MODELS


def load_metadata() -> dict[str, Any]:
    global _METADATA
    if _METADATA is None:
        _METADATA = json.loads((MODEL_DIR / "metadata.json").read_text())
    return _METADATA


def clean_payload(payload: Any) -> tuple[dict[str, Any], dict[str, str]]:
    if not isinstance(payload, dict):
        raise InputError("body", "Send applicant details as a JSON object.")
    model_values: dict[str, Any] = {}
    audit_values: dict[str, str] = {}
    for key, (low, high, field) in NUMERIC_INPUTS.items():
        value = payload.get(key)
        if isinstance(value, bool) or not isinstance(value, (int, float)) or not math.isfinite(value):
            raise InputError(key, f"{key} must be a finite number.")
        if value < low or value > high:
            raise InputError(key, f"{key} must be between {low} and {high}.")
        model_values[field] = float(value)
    for key, (field, allowed) in CATEGORICAL_INPUTS.items():
        value = payload.get(key)
        if not isinstance(value, str) or value not in allowed:
            raise InputError(key, f"{key} must be one of {sorted(allowed)}.")
        model_values[field] = value
    for key, allowed in (("gender", {"M", "F"}), ("marital_status", {"Married", "Single"})):
        value = payload.get(key)
        if not isinstance(value, str) or value not in allowed:
            raise InputError(key, f"{key} must be one of {sorted(allowed)}.")
        audit_values[key] = value

    total = model_values["Total_TL"]
    denominator = max(total, 1.0)
    model_values["active_account_ratio"] = min(max(model_values["Tot_Active_TL"] / denominator, 0.0), 1.0)
    model_values["missed_payment_rate"] = min(max(model_values["Tot_Missed_Pmnt"] / denominator, 0.0), 1.0)
    model_values["unsecured_account_ratio"] = min(max(model_values["Unsecured_TL"] / denominator, 0.0), 1.0)
    return model_values, audit_values


def build_vector(values: dict[str, Any], model: dict[str, Any]) -> list[float]:
    vector = [float(values[feature]) for feature in model["numeric_features"]]
    vector.extend(0.0 for _ in model["missing_indicator_features"])
    for feature in model["categorical_features"]:
        value = str(values[feature])
        vector.extend(1.0 if value == category else 0.0 for category in model["categories"][feature])
    if len(vector) != model["feature_count"]:
        raise RuntimeError("The request feature vector does not match the trained model schema.")
    return vector


def walk(vector: list[float], tree: dict[str, Any], strict: bool = False, sparse_zeros_missing: bool = False) -> int:
    node = 0
    while tree["left"][node] != -1:
        feature = tree["feature"][node]
        threshold = tree["threshold"][node]
        value = vector[feature]
        if sparse_zeros_missing and value == 0:
            left = bool(tree["default_left"][node])
        else:
            left = value < threshold if strict else value <= threshold
        node = tree["left"][node] if left else tree["right"][node]
    return node


def softmax(raw: list[float]) -> list[float]:
    maximum = max(raw)
    exp = [math.exp(value - maximum) for value in raw]
    total = sum(exp)
    return [value / total for value in exp]


def _vector_field_map(model: dict[str, Any]) -> list[str | None]:
    """Raw vector index -> the trained column name it belongs to, or None for
    the always-zero-at-inference missing-value indicators."""
    fields: list[str | None] = list(model["numeric_features"])
    fields.extend(None for _ in model["missing_indicator_features"])
    for cat in model["categorical_features"]:
        fields.extend(cat for _ in model["categories"][cat])
    return fields


def gb_class_contributions(vector: list[float], model: dict[str, Any], klass: int) -> list[float]:
    """Saabas path decomposition of one class's margin, walked from a virtual
    root of 0 so every stage's contribution is fully attributed to the splits
    actually taken, summed across all boosting stages for that class."""
    deltas = [0.0] * len(vector)
    for stage in model["stages"]:
        tree = stage[klass]
        node = 0
        value = 0.0
        while tree["left"][node] != -1:
            feature = tree["feature"][node]
            threshold = tree["threshold"][node]
            left = vector[feature] <= threshold
            child = tree["left"][node] if left else tree["right"][node]
            deltas[feature] += model["learning_rate"] * (tree["value"][child] - value)
            value = tree["value"][child]
            node = child
    return deltas


def grouped_contributions(vector: list[float], model: dict[str, Any], klass: int, values: dict[str, Any], favourable_class: bool) -> list[dict[str, Any]]:
    """Group raw per-column Saabas deltas back onto the original submitted
    fields (summing a categorical field's one-hot block into one entry).

    `favourable_class` says whether the predicted class itself is a good
    outcome (P1/P2) or a poor one (P3/P4). A "positive" direction always means
    the factor pushed toward the predicted class, but whether that reads as
    good news for the applicant depends on whether the predicted class is
    itself good news, so `tone` (not `direction`) is what the UI should use
    for red/green colouring.
    """
    field_map = _vector_field_map(model)
    totals: dict[str, float] = {}
    for delta, field in zip(gb_class_contributions(vector, model, klass), field_map):
        if field is None:
            continue
        totals[field] = totals.get(field, 0.0) + delta

    rows = []
    for trained_field, contribution in totals.items():
        key = TRAINED_TO_KEY.get(trained_field)
        if key is None:
            continue
        pushes_toward_predicted = contribution >= 0
        tone_is_good = pushes_toward_predicted == favourable_class
        rows.append({
            "field": key,
            "label": FIELD_LABELS.get(key, key),
            "value": values.get(trained_field),
            "contribution": contribution,
            "direction": "positive" if pushes_toward_predicted else "negative",
            "tone": "good" if tone_is_good else "bad",
            "note": FIELD_NOTES.get(key, "One of the factors the model weighed for this profile."),
        })
    rows.sort(key=lambda r: abs(r["contribution"]), reverse=True)
    return rows


def build_decision(gb_result: dict[str, Any], vector: list[float], model: dict[str, Any], values: dict[str, Any]) -> dict[str, Any]:
    probs = gb_result["class_probabilities"]
    score = round((probs["P1"] + probs["P2"]) * 100)
    predicted_class = gb_result["priority_class"]
    klass = LABELS.index(predicted_class)

    if score >= 60:
        band, color, headline = "approve", "good", "Loan recommended"
    elif score >= 35:
        band, color, headline = "review", "medium", "Refer for review"
    else:
        band, color, headline = "decline", "high", "Loan not recommended"

    # Whether the predicted class itself is a good outcome (P1/P2) is
    # independent of the score band, which only reflects how confident the
    # model is; a low-confidence P1 should still colour its P1-pushing
    # factors as good news, not bad.
    factors = grouped_contributions(vector, model, klass, values, favourable_class=predicted_class in ("P1", "P2"))[:6]
    # `tone` already accounts for whether the predicted class is itself
    # favourable, so good-tone factors are genuine strengths and bad-tone
    # factors are genuine things to fix, regardless of raw `direction`.
    good_factors = [f for f in factors if f["tone"] == "good"]
    bad_factors = [f for f in factors if f["tone"] == "bad"]
    if band == "approve":
        strengths = [REASSURANCE_TEXT[f["field"]] for f in good_factors if f["field"] in REASSURANCE_TEXT][:4]
        suggestions: list[str] = []
    else:
        suggestions = [IMPROVEMENT_SUGGESTIONS[f["field"]] for f in bad_factors if f["field"] in IMPROVEMENT_SUGGESTIONS][:4]
        if not suggestions:
            suggestions = ["Review this profile's recent payment and utilisation history with a loan officer."]
        strengths = []

    return {
        "score": score,
        "band": band,
        "color": color,
        "headline": headline,
        "predicted_class": predicted_class,
        "factors": factors,
        "suggestions": suggestions,
        "strengths": strengths,
    }


def score_one(vector: list[float], model: dict[str, Any]) -> dict[str, Any]:
    if model["kind"] == "gradient_boosting":
        raw = list(model["base"])
        for stage in model["stages"]:
            for klass, tree in enumerate(stage):
                raw[klass] += model["learning_rate"] * tree["value"][walk(vector, tree)]
        probabilities = softmax(raw)
    elif model["kind"] == "random_forest":
        total = [0.0] * len(LABELS)
        for tree in model["trees"]:
            leaf = tree["value"][walk(vector, tree)]
            mass = sum(leaf)
            for i, value in enumerate(leaf):
                total[i] += value / mass if mass else 0.25
        probabilities = [value / len(model["trees"]) for value in total]
    else:
        vector = [struct.unpack("f", struct.pack("f", value))[0] for value in vector]
        raw = list(model["base"])
        for tree in model["trees"]:
            node = walk(vector, tree, strict=True)
            if tree["left"][node] == -1:
                raw[tree["class"]] += tree["value"][node]
        probabilities = softmax(raw)

    by_class = {label: float(probabilities[i]) for i, label in enumerate(LABELS)}
    predicted = max(by_class, key=by_class.get)
    return {"priority_class": predicted, "confidence": by_class[predicted], "class_probabilities": by_class}


def predict(payload: Any) -> dict[str, Any]:
    values, demographics = clean_payload(payload)
    models = load_models()
    metadata = load_metadata()
    vectors = {name: build_vector(values, model) for name, model in models.items()}
    results = {name: score_one(vectors[name], model) for name, model in models.items()}
    primary = results["gradient_boosting"]["priority_class"]
    decision = build_decision(results["gradient_boosting"], vectors["gradient_boosting"], models["gradient_boosting"], values)
    return {
        **results,
        "decision": decision,
        "fairness": {
            "gender": demographics["gender"],
            "marital_status": demographics["marital_status"],
            "current_priority": primary,
            "other_gender_priority": primary,
            "other_marital_priority": primary,
            "sensitive_features_used_for_scoring": False,
            "test_group_audit": metadata["test_group_audit"],
        },
        "label": "Approved_Flag",
        "meaning": "historical_bank_priority_tier",
    }


class handler(BaseHTTPRequestHandler):
    def _send(self, status: int, body: dict[str, Any]) -> None:
        data = json.dumps(body).encode("utf-8")
        self.send_response(status)
        self.send_header("Content-Type", "application/json")
        self.send_header("Access-Control-Allow-Origin", "*")
        self.send_header("Content-Length", str(len(data)))
        self.end_headers()
        self.wfile.write(data)

    def do_OPTIONS(self) -> None:
        self.send_response(204)
        self.send_header("Access-Control-Allow-Origin", "*")
        self.send_header("Access-Control-Allow-Methods", "POST, OPTIONS")
        self.send_header("Access-Control-Allow-Headers", "Content-Type")
        self.end_headers()

    def do_POST(self) -> None:
        try:
            length = int(self.headers.get("Content-Length", 0))
            payload = json.loads(self.rfile.read(length).decode("utf-8")) if length else {}
            self._send(200, predict(payload))
        except (json.JSONDecodeError, UnicodeDecodeError):
            self._send(400, {"error": "body", "message": "Request body must be valid JSON."})
        except InputError as exc:
            self._send(400, {"error": exc.field, "message": exc.message})
        except FileNotFoundError:
            self._send(503, {"error": "model", "message": "Indian model files are missing. Run py ml/train_cibil.py --download, then py ml/train_cibil.py."})
        except Exception as exc:  # noqa: BLE001
            self._send(500, {"error": "model", "message": f"Indian model scoring failed: {exc}"})

    def log_message(self, format: str, *args: Any) -> None:  # noqa: A002
        pass
