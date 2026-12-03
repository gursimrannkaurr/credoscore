<section class="chapter-opener">
<p class="op-num">CHAPTER 6</p>
<p class="op-title">ANNEXURES</p>
<p class="op-lo">Learning Objectives</p>

- Attach sample inputs and screen snapshots
- Attach sample outputs and screen snapshots
- Attach important source code

</section>

# CHAPTER 6: ANNEXURES

## A-1 Sample Inputs

The following screenshots were captured afresh from the live deployed application at `https://credoscore-gk.vercel.app`, after the pivot to the Indian Bank and CIBIL dataset described in Chapter 3.

<div class="annexure-shot">

![Figure A-1 Brief landing page: dataset, task and model summary](../assets/screens/fresh/cibil-landing.png)

</div>

<div class="annexure-shot">

![Figure A-2 Assess page introduction and the start of the application form](../assets/screens/fresh/cibil-assess-intro.png)

</div>

<div class="annexure-shot">

![Figure A-3 The decision banner: headline, predicted priority tier and score meter, for the default sample profile](../assets/screens/fresh/cibil-decision-top.png)

</div>

## A-2 Sample Outputs

Figure A-3 shows the result of submitting the form's pre-filled default profile: a borderline case the sample was deliberately chosen to produce, rather than an unrealistically perfect one. Figure A-4 shows the factor-by-factor explanation beneath it.

<div class="annexure-shot">

![Figure A-4 The factor-by-factor explanation and the resulting suggestions for the same assessment](../assets/screens/fresh/cibil-decision-factors.png)

</div>

Selected source code of the model, scoring API and front end follows.

## A-3 Coding

The listings below are the current `api/predict-cibil.py`, the file actually deployed behind the live Assess page. An earlier phase of this project's equivalent code (`api/predict.py`, against the UCI German Credit data) is superseded and no longer reachable from the interface.

#### A-3.1 api/predict-cibil.py (clean_payload)

Every submitted field is checked before a vector is ever built: numeric fields for type, finiteness and documented bounds; categorical fields against the exact category list the model was trained on; gender and marital status are validated too, but kept in a separate dictionary, `audit_values`, that never reaches the model. The three derived ratio features are computed here, each guarded against dividing by zero.

```python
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
```

#### A-3.2 api/predict-cibil.py (gb_class_contributions)

This is the function behind the decision panel's "Why this result" list. For one predicted class, it walks every tree in Gradient Boosting's exported ensemble a second time, attributing the change in value at every split along the path to the feature that split tested, starting from a virtual value of zero so the per-feature deltas sum exactly to that class's score, with nothing approximated. The same virtual-root technique was used for the single log-odds margin in an earlier phase of this project; here it is applied once per class.

```python
def gb_class_contributions(vector: list[float], model: dict[str, Any], klass: int) -> list[float]:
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
```

#### A-3.3 api/predict-cibil.py (build_decision)

Turns Gradient Boosting's output into the plain decision shown on screen: a 0-to-100 score (the combined probability of the two more favourable tiers), a band chosen by a fixed threshold, and either a strengths list or a suggestions list built from the top contributing factors, each checked against a plain-language lookup table before it is shown.

```python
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

    factors = grouped_contributions(vector, model, klass, values, favourable_class=predicted_class in ("P1", "P2"))[:6]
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

    return {"score": score, "band": band, "color": color, "headline": headline,
            "predicted_class": predicted_class, "factors": factors,
            "suggestions": suggestions, "strengths": strengths}
```

#### A-3.4 api/predict-cibil.py (handler)

The HTTP entry point is a plain `BaseHTTPRequestHandler`, the form Vercel's Python runtime supports with no framework at all. It answers CORS preflights, reads the body, and guarantees every failure comes back as a 400, 503 or 500 with a short message rather than a raw server error.

```python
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
```

