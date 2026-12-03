<section class="chapter-opener">
<p class="op-num">CHAPTER 3</p>
<p class="op-title">SYSTEM DESIGN</p>
<p class="op-lo">Learning Objectives</p>

- Explain the system's architecture, module hierarchy and project structure
- Design the data structures and process models: ERD, DFD, use case diagram and flowcharts
- Describe the input design, the output design, the REST API and the security design
- Describe how the scoring model was selected, tuned, calibrated, evaluated and explained

</section>

# CHAPTER 3: SYSTEM DESIGN

## 3.1 Design Methodology

The system was designed top-down: architecture, module boundaries, folder structure, data design, then screens. Structured design tools were used throughout: an ERD for the data the system reads and writes, DFDs for the movement of a request through the scoring pipeline, a use case diagram for actor-system interaction, and flowcharts and a state diagram for training and scoring.

### 3.1.1 System Architecture

The Loan Default Risk Predictor follows a three-tier architecture, shown in Figure 3.1. The browser never evaluates a model itself; every scoring request goes to a server-side function, and every reusable number used to build a page is read from a JSON artifact at build time.

![Figure 3.1 Three-tier architecture of the Loan Default Risk Predictor](../assets/figures/fig-3-1-architecture.png)

- **Presentation layer.** Next.js 16 App Router pages (Brief, Assess, The book, Methodology) rendered on the server and hydrated as React 19 client islands only where interaction is required, for example the applicant form and the cutoff slider.
- **Application layer.** Vercel hosts the Next.js server and three standard-library Python functions, `api/predict.py`, `api/predict-compare.py` and `api/portfolio.py`, the only parts of the system the browser calls over the network at runtime.
- **Data layer.** Three JSON artifacts, `model/model.json`, `model/model_xgboost.json`, `model/model_random_forest.json`, plus `model/portfolio.json`, hold the three fitted ensembles and the precomputed portfolio aggregates. A separate offline path, `ml/train.py`, reads the raw dataset with pandas and scikit-learn and writes all four; it never runs in production.

### 3.1.2 Module Hierarchy

The system divides into four modules, shown in Figure 3.2: the training pipeline, the scoring API, the web interface and the test suite. The training pipeline prepares data, benchmarks candidate models, tunes and calibrates gradient boosting, exports all three deployed artifacts. The scoring API validates a request, walks the relevant ensemble(s), calibrates and bands the result, explains it where applicable and serves the portfolio analytics. The web interface covers the four pages reachable from the navigation bar. The test suite is the notebook's model tests together with the API and UI test scripts described in Chapter 4.

![Figure 3.2 Module hierarchy of the Loan Default Risk Predictor](../assets/figures/fig-3-2-modules.png)

### 3.1.3 Project Structure

The repository's folder and file structure is summarised in Table 3.1, verified against the project tree after the user interface was rebuilt.

<p class="table-caption">Table 3.1 Folder and file structure</p>

<table class="dense">
<colgroup><col style="width:34%"><col style="width:66%"></colgroup>
<thead><tr><th>File / Folder</th><th>Purpose</th></tr></thead>
<tbody>
<tr><td><code>app/layout.tsx</code>, <code>app/page.tsx</code>, <code>app/globals.css</code></td><td>Root layout, Brief landing page, global stylesheet.</td></tr>
<tr><td><code>app/assess/</code>, <code>app/portfolio/</code>, <code>app/model/</code></td><td>The Assess, The book and Methodology pages.</td></tr>
<tr><td><code>app/error.tsx</code>, <code>app/not-found.tsx</code></td><td>Route-level error and 404 screens.</td></tr>
<tr><td><code>components/assess/</code></td><td>Applicant form, workbench, waterfall, cutoff control, PD meter, verdict stamp, model comparison, presets.</td></tr>
<tr><td><code>components/portfolio/</code></td><td>Risk-band split, cutoff explorer, decile chart/table, segment explorer.</td></tr>
<tr><td><code>components/model/</code></td><td>Benchmark table, calibration chart, cutoff table, importance bars, ROC chart.</td></tr>
<tr><td><code>components/landing/</code></td><td>Calibration miniature, cost-asymmetry panel, decile staircase, decision pipeline diagram.</td></tr>
<tr><td><code>components/site/</code>, <code>components/editorial/</code></td><td>Nav, footer, theme toggle; shared layout primitives (section, stat, figure, reveal).</td></tr>
<tr><td><code>components/ui/</code>, <code>components/charts/chart-kit.tsx</code></td><td>Radix-based primitives and the shared Recharts configuration.</td></tr>
<tr><td><code>lib/types.ts</code>, <code>lib/format.ts</code>, <code>lib/utils.ts</code></td><td>Shared types, label/number formatters, the <code>cn()</code> helper.</td></tr>
<tr><td><code>lib/decision.ts</code>, <code>lib/portfolio.ts</code>, <code>lib/model-meta.ts</code></td><td>Client decision mirror, portfolio reader, server-only model metadata reader.</td></tr>
<tr><td><code>lib/api.ts</code></td><td>The typed <code>predict()</code>/<code>predictCompare()</code> clients for the scoring endpoints.</td></tr>
<tr><td><code>api/predict.py</code>, <code>api/predict-compare.py</code>, <code>api/portfolio.py</code></td><td>The three Python functions deployed as Vercel serverless functions.</td></tr>
<tr><td><code>ml/train.py</code>, <code>ml/dev_server.py</code></td><td>Offline training pipeline; local dev server mirroring the three functions on ports 8001/8002/8003.</td></tr>
<tr><td><code>model/model.json</code>, <code>model/model_xgboost.json</code>, <code>model/model_random_forest.json</code>, <code>model/portfolio.json</code></td><td>Exported ensembles (gradient boosting, XGBoost, random forest) and precomputed portfolio aggregates.</td></tr>
<tr><td><code>data/german_credit.csv</code></td><td>The cleaned, re-labelled training dataset.</td></tr>
<tr><td><code>notebook.ipynb</code></td><td>Reproducibility and quality-gate tests (Chapter 4).</td></tr>
<tr><td><code>docs/</code></td><td>Internal engineering notes (architecture, data, model, testing, deployment, limitations).</td></tr>
<tr><td><code>vercel.json</code>, <code>next.config.ts</code></td><td>Function bundling config and the local rewrite to the three Python servers.</td></tr>
</tbody>
</table>

## 3.2 Database Design

The system has no transactional database. Its data design covers the training dataset and the JSON artifacts the API reads.

### 3.2.1 ERD

An applicant submits one loan application, which carries exactly one credit position and receives exactly one prediction per deployed model; a boosting-model prediction is explained by per-factor contributions, while the Random Forest result has no contribution list. The diagram shows conceptual relationships; field details appear in the tables below, and applicant records are not persisted. The relationships are drawn in Figure 3.3.

![Figure 3.3 Entity Relationship Diagram of the Loan Default Risk Predictor](../assets/figures/fig-3-3-erd.png)

#### Collection Structure

The training dataset's twenty-two scored fields, nineteen numeric and three categorical, are structured as shown in Table 3.2. Two further fields, gender and marital status, are collected but kept out of every model's feature matrix; they are discussed separately below.

<p class="table-caption">Table 3.2 Structure of the training dataset (fields used)</p>

| Field | Type | Source column | Notes |
| --- | --- | --- | --- |
| age | Numeric | AGE | Years |
| monthly_income | Numeric | NETMONTHLYINCOME | Rupees |
| employer_months | Numeric | Time_With_Curr_Empr | Months with current employer |
| credit_score | Numeric | Credit_Score | CIBIL score, 300–900 |
| total_trades | Numeric | Total_TL | Total credit accounts |
| active_trades | Numeric | Tot_Active_TL | Active credit accounts |
| missed_payments | Numeric | Tot_Missed_Pmnt | Count of missed payments |
| delinquency_events | Numeric | num_times_delinquent | Past delinquency events |
| recent_dpd_30_plus | Numeric | num_times_30p_dpd | Count of 30+ days-past-due events |
| recent_delinquency_12m | Numeric | num_deliq_12mts | Delinquencies in the last 12 months |
| recent_payment_days | Numeric | time_since_recent_payment | Days since the most recent payment |
| personal_loan_accounts | Numeric | PL_TL | Personal loan accounts |
| credit_card_utilization | Numeric | CC_utilization | 0–1 |
| recent_enquiries_12m | Numeric | enq_L12m | Credit enquiries in the last 12 months |
| secured_accounts | Numeric | Secured_TL | Secured credit accounts |
| unsecured_accounts | Numeric | Unsecured_TL | Unsecured credit accounts |
| active_account_ratio | Numeric (derived) | — | Active accounts divided by total accounts |
| missed_payment_rate | Numeric (derived) | — | Missed payments divided by total accounts |
| unsecured_account_ratio | Numeric (derived) | — | Unsecured accounts divided by total accounts |
| education | Categorical | EDUCATION | 7 categories |
| recent_product | Categorical | last_prod_enq2 | 6 categories |
| first_product | Categorical | first_prod_enq2 | 6 categories |

The three derived ratio fields are computed once at training time, with their denominators protected against division by zero, and recomputed the same way inside the API at request time. A `PROSPECTID` column joins the two source workbooks one-to-one and is dropped before fitting; it identifies a row and carries no predictive meaning. The two workbooks also carry gender and marital status for every applicant. Both are read in and both are excluded from the feature matrix given to all three models: the Assess page shows them only in a fairness what-if that cannot change the submitted score, and reports their historical priority-label mix on the test split as a fairness summary, not a formal audit. Figure 3.14 plots that mix; note the gap between married and single applicants, a real difference in the historical label this precaution does not explain away.

![Figure 3.14 Historical priority-tier mix by gender and marital status, holdout sample](../assets/charts/fig-3-14-cibil-fairness-mix.png)

Each of the three categorical fields is one-hot encoded; Table 3.3 gives the resulting column counts.

<p class="table-caption">Table 3.3 Encoding of categorical fields</p>

| Field | Categories | One-hot columns |
| --- | --- | --- |
| education | 7 | 7 |
| recent_product | 6 | 6 |
| first_product | 6 | 6 |

The nineteen numeric fields pass through unscaled. Three of them (time since recent payment, credit card utilisation, enquiries in the last 12 months) had missing values in training, so the pipeline's imputer also carries a binary missing-value indicator for each of those three; a live request never leaves these fields blank, so all three indicators are always 0 at inference. The three categorical fields become 19 binary columns. The full vector therefore has 19 numeric + 3 missing-value indicators + 19 one-hot columns = 41 columns, shared by Gradient Boosting, XGBoost and Random Forest. For example, `education = GRADUATE` sets its matching indicator to 1 and the other six education indicators to 0.

`model/model.json`, the deployed artifact, is structured as shown in Table 3.4.

<p class="table-caption">Table 3.4 Structure of model.json</p>

| Key | Type | Description |
| --- | --- | --- |
| model_version | String | Semantic version of the exported artifact ("1.0.0"). |
| model_type | String | "gradient_boosting". |
| trained_on_rows | Integer | 1,000. |
| numeric_features, categorical_features | Array of String | The six numeric and six categorical field names, in vector order. |
| categories | Object | Category list per categorical field, in encoding order. |
| learning_rate | Number | 0.05. |
| base_value | Number | The ensemble's starting log-odds, ln(0.3 / 0.7). |
| platt_a, platt_b | Number | The Platt scaling coefficients fitted on out-of-fold margins. |
| trees | Array of Object | 120 fitted trees in this retraining run, each with left, right, feature, threshold and value arrays. |
| base_rate | Number | 0.30, the dataset's observed default rate. |
| cutoff | Number | 0.25, the deployed approval cutoff. |
| metrics, benchmark | Object | Out-of-fold evaluation metrics and the cross-validated model comparison. |
| hyperparameters | Object | The selected values from the randomised search. |

#### Validations, Verifications and Normalization

- Field-level validation: the API checks that all twenty-two scored fields are present, that the nineteen numeric fields are finite numbers within their documented bounds, and that the three categorical fields hold a value from the trained category list; any failure is rejected before scoring.
- Missing-value handling: the source dataset marks a missing value as -99999; preprocessing converts this to a true missing value and fills it with the training median (numeric fields) or the most common training value (categorical fields).
- Parity check: at export time, the hand-written tree walk is compared against the fitted scikit-learn/XGBoost pipeline's output on the training data.
- Encoding normalisation: an unseen category in the request is rejected outright rather than silently mapped to a default, since the one-hot scheme has no "unknown" column.
- Privacy: gender and marital status are collected only for the fairness what-if and are never part of the feature matrix; no applicant's input or output is persisted anywhere, and the API is stateless. The project has not completed a formal fairness audit.

### 3.2.2 DFD

Figure 3.4 is the context-level diagram (Level 0), which treats scoring and analytics as a single process bounded by three external entities. Figure 3.5 breaks that process into six processes at Level 1. The model-file connections supply the encoding settings and fitted trees; the encoded applicant row contains 41 values, drawn only from the nineteen numeric fields, three missing-value indicators and the three one-hot-encoded categorical fields, never from gender or marital status.

![Figure 3.4 Context Level DFD (Level 0)](../assets/figures/fig-3-4-dfd0.png)

![Figure 3.5 Level 1 DFD](../assets/figures/fig-3-5-dfd1.png)

<p class="table-caption">Table 3.5 Description of Level 1 processes</p>

| No. | Process | Description |
| --- | --- | --- |
| 1.0 | Validate input | Checks that all thirteen fields are present, numeric fields are in bounds, categorical fields are known, and the instalment-to-income rule holds; rejects with a field-level 400 otherwise. |
| 2.0 | Encode features | Builds the 42-column vector (6 numeric values plus 36 one-hot indicators) from the validated fields, in the exact numeric-then-categorical order recorded in D1. |
| 3.0 | Score ensemble | Walks all 120 trees in the current gradient boosting ensemble, accumulating a raw log-odds margin and a per-feature path contribution. |
| 4.0 | Calibrate & band | Applies Platt scaling to the raw margin to obtain a probability of default, then assigns a risk band and a decision using the stored cutoff. |
| 5.0 | Explain | Groups the per-feature contributions by source field and rescales them so they sum exactly to the probability minus the base rate. |
| 6.0 | Serve portfolio analytics | Reads D2 and returns the precomputed cutoff curve, deciles, calibration bins, feature importance and segments without any further computation. |

Data stores: D1 contains the exported model files and their encoding and calibration metadata; D2 is portfolio.json, containing the precomputed, out-of-fold portfolio aggregates. The training dataset is read only by the separate offline pipeline and is outside this runtime DFD.

#### Use Case Diagram

Three actors use the system: a loan officer, who scores individual applicants; a risk analyst, who studies the portfolio-level analytics; and a model maintainer, who retrains and redeploys the artifact. Their use cases are shown in Figure 3.6.

![Figure 3.6 Use case diagram](../assets/figures/fig-3-6-usecase.png)

<p class="table-caption">Table 3.6 Use case description: Assess an applicant</p>

| Item | Description |
| --- | --- |
| Actor | Loan officer |
| Pre-condition | The officer has opened the Assess page and has the applicant's twelve field values, or chooses a sample file instead. |
| Main flow | 1. The officer fills in the applicant form, or loads a sample file. 2. The officer submits the form. 3. The browser posts thirteen fields to `/api/predict-compare`. 4. The server validates and encodes the fields, then scores and calibrates all three models. 5. The server returns each probability, risk band, score and recommendation. 6. The browser renders the comparison and Gradient Boosting explanation. |
| Alternate flow | Validation fails: the offending field is highlighted with an inline message and focus moves to it, and nothing is submitted. Scoring service unreachable: a friendly error replaces the result panel and the form stays filled in so the officer can retry. |
| Post-condition | A risk slip with the probability of default, the band, the score and the decision is shown, and the officer may move the what-if cutoff slider to see how the recommendation would change. |

#### Process Flowcharts

Figure 3.7 is the flowchart of the offline training pipeline. Figure 3.8 is the flowchart of a single scoring request. Figure 3.9 is a state diagram of the decision an applicant's probability of default is mapped onto at the deployed cutoff.

![Figure 3.7 Flowchart of the training process](../assets/figures/fig-3-7-training-flow.png)

![Figure 3.8 Flowchart of the scoring process](../assets/figures/fig-3-8-predict-flow.png)

The decision-state diagram uses the default cutoff of 25%; its boundaries change when the cutoff is adjusted.

![Figure 3.9 State diagram of an applicant's decision](../assets/figures/fig-3-9-decision-state.png)

## 3.3 Input Design

All data enters the system through the applicant form on the Assess page, which is divided into three sections. Required fields and bounded number inputs give the officer quick feedback in the browser, and every rule is checked again on the server, since the browser's checks can be bypassed by calling the API directly.

<p class="table-caption">Table 3.7 Applicant, loan and credit position sections</p>

| Section | Field | Control | Validation |
| --- | --- | --- | --- |
| Applicant | Age | Number box (years) | Required; 18–100 |
| Applicant | Years employed | Number box (years, 0.5 step) | Required; 0–50 |
| Applicant | Job type | Drop-down | Required; one of four trained categories |
| Applicant | Housing | Drop-down | Required; one of three trained categories |
| Applicant | Monthly income | Number box (DM) | Required; 1–1,000,000 |
| Loan | Amount | Number box (DM) | Required; 1–1,000,000 |
| Loan | Duration | Number box (months) | Required; 1–120 |
| Loan | Purpose | Drop-down | Required; one of ten trained categories |
| Credit position | Credit history | Drop-down | Required; one of five trained categories |
| Credit position | Checking account | Drop-down | Required; one of four trained categories |
| Credit position | Savings account | Drop-down | Required; one of five trained categories |
| Credit position | Existing credit lines | Number box | Required; 0–20 |

A cross-field rule runs after the four sections: the implied monthly instalment (amount divided by duration) may not exceed four times the monthly income, and the error is attached to the amount field when it does.

<p class="table-caption">Table 3.8 Sample files and what-if controls</p>

| Field | Control | Values |
| --- | --- | --- |
| Sample file | Toggle buttons | Typical file, Strong file, Stretched file; each loads a complete, realistic set of the thirteen fields |
| What-if cutoff | Slider | 5%–60%, 1-point steps, starting at the deployed cutoff (25%) |

## 3.4 Output Design

Output is presented as one decision panel rather than a single number. The following outputs are described below, and the corresponding screenshots are attached in Annexure A-2.

- The decision banner: a plain headline, "Loan recommended", "Refer for review" or "Loan not recommended", coloured green, amber or red, with the predicted priority tier shown underneath it.
- The score meter: a 0-to-100 score, drawn as a filled bar, equal to Gradient Boosting's combined probability for the two more favourable tiers (P1 and P2), turned into a percentage.
- The factor list ("Why this result"): the handful of fields that mattered most for one profile, each with its submitted value, a directional arrow, and a one-line plain-language reason it is relevant at all; colour here reflects whether that factor is actually good or bad news for the predicted tier, not just the raw sign of its effect.
- Either a "What's keeping this strong" list (when the result is favourable) or a "What would improve this" list (when it is not), built from the same factors.
- A compact three-model comparison row beneath the decision panel, showing each of Gradient Boosting, XGBoost and Random Forest's predicted tier and confidence, kept visually secondary to the main decision.
- Error messages, shown inline next to the offending field or as a form-level banner, for example a numeric field outside its documented bounds or an unrecognised category value.

An earlier version of this interface additionally showed a long paragraph explaining the P1-to-P4 labels, a bare per-model percentage row with no explanation, a separate panel listing the raw cleaned numbers behind the scenes, and a fairness what-if paragraph with two holdout-group tables. All of that computation still exists in the deployed system (§3.2.1, §3.6) and is still used to build the panel above; it is simply no longer shown on this one screen, so a visitor sees one plain decision rather than several technical panels at once.

## 3.5 Code Design and Development

### 3.5.1 REST API Design

The system exposes three read endpoints, each implemented as a standard-library Python function, listed in Table 3.9.

<p class="table-caption">Table 3.9 REST API endpoints</p>

| Verb | Endpoint | Access | Purpose |
| --- | --- | --- | --- |
| POST | /api/predict | Public | Score one applicant against the deployed gradient boosting model and return the probability, band, score, decision and contributions |
| OPTIONS | /api/predict | Public | CORS preflight; returns 204 |
| POST | /api/predict-compare | Public | Score one applicant against all three deployed models (gradient boosting, XGBoost, random forest) and return all three results in one response, so the interface can show whether they agree |
| OPTIONS | /api/predict-compare | Public | CORS preflight; returns 204 |
| GET | /api/portfolio | Public | Return the precomputed portfolio aggregates, cached for one hour |
| OPTIONS | /api/portfolio | Public | CORS preflight; returns 204 |

The prediction response's fields are listed in Table 3.10.

<p class="table-caption">Table 3.10 Prediction response fields</p>

| Field | Type | Description |
| --- | --- | --- |
| probability_of_default | Number | The calibrated probability, rounded to four decimal places. |
| risk_band | String | "low", "medium" or "high". |
| score | Integer | 850 minus 550 times the probability, rounded. |
| decision | String | "approve", "approve_with_conditions", "refer_for_review" or "decline". |
| cutoff | Number | The deployed approval cutoff used for the decision. |
| contributions | Array of Object | One entry per source field: feature, label, value and contribution, sorted by the size of the contribution. |
| base_rate | Number | The dataset's observed default rate (0.30). |
| model_version | String | The deployed artifact's version. |

### 3.5.2 Security Design

Security was treated as a design requirement from the start, even though the system holds no user accounts and no personal data:

- Strict input validation: every field is checked for presence, type and range before anything else runs, and an unseen category is rejected rather than coerced.
- A single error shape: every rejected request returns HTTP 400 with `{error, message}` and no stack trace; the handler guards the whole body in a try/except, so there are no 500s for bad input.
- Statelessness: nothing an applicant submits is written anywhere; each request is scored and forgotten.
- No secrets: the deployed functions need no API key, database password or signing secret.
- Open CORS by design: `Access-Control-Allow-Origin: *` is set on every endpoint, acceptable because every endpoint is read-only, stateless and free of personal data.
- Gender and marital status are collected but never added to the feature matrix; changing either in the fairness what-if cannot change a model's score by construction. The what-if instead reports each group's historical priority-label mix on the holdout. No formal fairness audit has tested disparities or proxy effects in the fields that remain.
- Deployment hygiene: `vercel.json`'s `excludeFiles` keeps the dataset, the notebook and the documentation out of the deployed function bundle.
- Validation is mirrored, not shared: the same bounds and instalment rule are enforced independently in `assess-form.tsx` and `api/predict.py`, so a request can never bypass the rule by skipping the browser.

### 3.5.3 Important Code Segments

Scoring loop (`api/predict.py`). Each tree's path contribution is attributed from a virtual root value of 0, not the tree's real root value, which is what makes the contributions exactly additive across the whole ensemble. The same function also decides the split direction per model type, since Gradient Boosting and XGBoost do not agree on how a tie at the threshold is routed (§3.6.8 explains why).

![Figure 3.16 score(): walking the tree ensemble to accumulate the raw margin and its factor contributions](../assets/code/score-tree-walk.png)

Platt calibration and the decision rule (`api/predict.py`). The raw margin is passed through a logistic sigmoid with the fitted A and B coefficients, and the calibrated probability is compared against the cutoff at three multipliers to choose a decision:

![Figure 3.17 decision_for() and score_to_display(): the cutoff rule and the 300-850 score mapping](../assets/code/decision-rule.png)

The raw, log-odds-space contributions are rescaled afterwards into probability space so they sum exactly to the probability minus the base-rate probability, and the same bounds and instalment rule are checked a second time in the browser, in `components/assess/assess-form.tsx`, so the officer sees an inline error instead of waiting on a round trip. Both excerpts, along with the training pipeline's tree export and the Platt fit, are given in Annexure A-3.

## 3.6 Model Design and Development

### 3.6.1 Data Preparation

The training pipeline, `ml/train_cibil.py`, loads the two source workbooks of the Leading Indian Bank and CIBIL Real-World Dataset and joins them one-to-one on `PROSPECTID`, after checking that the identifier is unique in both files. The joined table holds 51,336 rows. Twenty-two fields are used for scoring (nineteen numeric, three categorical); gender and marital status are read in but kept out of the feature matrix, for the reasons given in §3.2.1. The source's -99999 missing-value marker is converted to a true missing value, then filled with the training median (numeric) or the most common training value (categorical); the imputer also keeps a missing-value indicator column for each of the three numeric fields that actually had gaps in training. Three ratio features, active-account share, missed-payment rate and unsecured-account share, are derived from the raw counts. The nineteen numeric fields pass through unscaled; the three categorical fields produce 19 one-hot columns. The resulting feature vector has 19 + 3 + 19 = 41 values and is shared by all three models. A stratified 80/20 split (seed 42) sets aside 10,268 rows as a holdout, leaving 41,068 for training.

**Feature extraction in plain language.** The model cannot use category words directly. Cleaning fills in missing bureau values, derives the three ratio features, and turns each category into one indicator per observed value. At prediction time, the API validates the twenty-two scored fields, keeps the nineteen numeric values, then expands each category into one indicator per category in the model's saved order. For example, `education = GRADUATE` becomes a 1 in the GRADUATE column and 0 in the other six. Combining those numeric, missing-value-indicator and one-hot values makes one fixed 41-number row; each model traverses that same row through its trees. This is preprocessing and feature engineering (often described broadly as feature extraction), not an image or text embedding step.

### 3.6.2 Model Selection

Gradient Boosting, XGBoost and Random Forest were each trained on the same stratified 80/20 split (41,068 training rows, 10,268 held out, seed 42) to predict the four-class `Approved_Flag` priority label. Gradient Boosting and XGBoost were fitted with inverse-frequency sample weights, and Random Forest with balanced subsampling, since the P2 class makes up well over half the rows. A probability cutoff and a cost matrix, meaningful for a two-outcome decision, do not apply to a four-class label; the equivalent evidence for how well each model separates the four classes is the per-class precision and recall in Table 3.13. The three models' overall results are given in Table 3.11.

<p class="table-caption">Table 3.11 Test-split benchmark of the three trained models (10,268 held-out rows)</p>

| Model | Accuracy | Balanced accuracy | Macro F1 | Log loss |
| --- | --- | --- | --- | --- |
| Gradient Boosting | 0.9944 | 0.9883 | 0.9891 | 0.0110 |
| XGBoost | 0.9942 | 0.9879 | 0.9885 | 0.0113 |
| Random Forest | 0.9866 | 0.9749 | 0.9806 | 0.1731 |

![Figure 3.10 Holdout benchmark of the three trained models](../assets/charts/fig-3-10-cibil-benchmark.png)

These figures measure how well each model reproduces the bank's own historical priority label on a random holdout of the same source. They are not a measure of predicting a future, independently verified repayment outcome, and the report does not present them as one.

Gradient Boosting was kept as the primary explained result, with XGBoost and Random Forest deployed alongside it for cross-verification, because once trained it matched or exceeded the other two on every metric above, and it needs no third-party package at inference time once exported. The reasoning behind each candidate's place in this comparison is set out qualitatively in Table 3.11.1.

<p class="table-caption">Table 3.11.1 Qualitative rationale for the model benchmark</p>

| Model | Why it was implemented | Why it was chosen as a candidate | What distinguishing quality led to the final choice |
| --- | --- | --- | --- |
| Random Forest | Independently trained trees over bootstrap samples and random feature subsets, with balanced subsampling for the class imbalance. | Averaging many independently trained trees' leaf probabilities reduces reliance on any one tree and gives a bagging-based contrast to boosting. | Accuracy **0.9866**, macro F1 **0.9806**; the weakest of the three on log loss (0.1731), since averaged leaf probabilities are less sharply separated than a boosted margin. |
| Gradient Boosting (deployed primary) | A sequential boosting ensemble, each new tree correcting the error left by the ensemble so far, trained with inverse-frequency sample weights. | Trees built in sequence tend to separate a dominant class from rare ones more sharply than bagging, which matters given how much more common P2 is than P1, P3 or P4. | Accuracy **0.9944**, macro F1 **0.9891**, the best of the three; it is the primary result and exports to a compact tree format the API can score without machine learning libraries. |
| XGBoost | A regularised, histogram-based boosting implementation, also trained with inverse-frequency sample weights. | Checks whether XGBoost's added regularisation and histogram splitting improve on the same task as plain Gradient Boosting. | Accuracy **0.9942**, macro F1 **0.9885**, almost identical to Gradient Boosting; it provides a second, independently fitted boosting comparison. |

### 3.6.2a Input Factors Used in the Assessment, and Why Each Matters

Table 3.2 (§3.2.1) already lists the twenty-two scored fields by type and source column. Table 3.11.2 below sets out, for each of those fields, what it actually measures and why it was judged relevant to classifying an applicant's credit priority tier, so that the choice of inputs can be defended on its own merits rather than taken on trust.

<p class="table-caption">Table 3.11.2 Input factors used in the assessment and their relevance</p>

| Factor | What it measures | Why it matters for the assessment |
| --- | --- | --- |
| Age | The applicant's age in years. | A broad proxy for financial experience and life stage; very young or very old applicants can carry a different risk profile from the middle of the distribution. |
| Net monthly income | Take-home income reported by the applicant. | A direct measure of repayment capacity: a given loan or credit exposure is easier to service against a higher income. |
| Time with current employer | Months in the current job. | A proxy for income stability; a longer, unbroken tenure generally implies steadier cash flow than frequent job changes. |
| Education | Highest qualification, in seven bands from school-leaving to postgraduate/professional. | A proxy for occupational stability and long-run earning trajectory, independent of current income alone. |
| CIBIL score | The applicant's bureau-wide credit score (300 to 900), summarising past behaviour across all lenders. | The single most bureau-trusted summary signal; it already blends many years of an applicant's credit history into one number. |
| Total credit accounts | Count of all credit accounts (trade lines) on record. | Indicates overall credit experience and exposure; both an unusually high and an unusually low count are informative. |
| Active accounts | Count of those accounts currently open and in use. | Shows how much of the applicant's total credit history is a live, current obligation rather than historical. |
| Missed payments | Count of payments missed across all accounts. | Direct historical evidence of repayment failure, the most literal signal available. |
| Past delinquency events | Count of past instances of falling seriously behind on payments. | Captures the severity of past repayment problems, not just an isolated missed instalment. |
| 30+ DPD events | Count of events at least 30 days past due. | A stricter lateness threshold than a single missed payment; it isolates more serious repayment lapses. |
| Delinquencies (12 months) | Delinquent events in the last year specifically. | Recency-weighted behaviour: a problem last month is a stronger signal than one from several years ago. |
| Days since recent payment | How long ago the most recent bureau-recorded payment was made. | An unusually large gap can flag a dormant or distressed account rather than a simply well-behaved one. |
| Personal loan accounts | Count of unsecured personal loan accounts specifically. | Personal loans carry no collateral, so a concentration of them is a different risk shape from secured borrowing. |
| Credit card utilisation | Share of available card limit currently drawn (0 to 1). | A well-established stress indicator in credit scoring: sustained high utilisation often precedes repayment trouble. |
| Credit enquiries (12 months) | Count of lender credit checks in the last year. | Frequent recent enquiries can indicate active, possibly urgent, credit-seeking behaviour. |
| Secured accounts | Count of accounts backed by collateral. | Secured exposure is typically lower risk per account than unsecured exposure, so the mix matters, not just the total. |
| Unsecured accounts | Count of accounts with no collateral. | The counterpart to secured accounts; a larger unsecured share raises the exposure's overall risk shape. |
| Active-account ratio (derived) | Active accounts divided by total accounts. | Normalises exposure so an applicant with 3 of 5 accounts active is compared fairly with one with 30 of 50 active. |
| Missed-payment rate (derived) | Missed payments divided by total accounts. | Scales raw missed-payment counts by how much credit history the applicant actually has, making the figure comparable across applicants. |
| Unsecured-account ratio (derived) | Unsecured accounts divided by total accounts. | A normalised view of how much of an applicant's credit mix is the higher-risk, uncollateralised kind. |
| Most recent product enquiry | The type of credit product (personal loan, credit card, consumer loan, and so on) most recently sought. | Shows the applicant's current credit intent, which can differ meaningfully from their older, established accounts. |
| First recorded product enquiry | The type of credit product that first appears in the applicant's bureau history. | Gives a sense of how the applicant's credit history began, as a point of comparison against where it stands now. |

Gender and marital status are also present in the source records but are deliberately excluded from this list; §3.2.1 and Chapter 5 set out why, and how that exclusion is enforced in the code.

### 3.6.3 Handling Class Imbalance

No separate hyperparameter search was run for this dataset; the three models used the configuration each library trains with by default. The practical tuning concern here was the P2 class making up well over half the test split, which a model can satisfy by defaulting to P2 and still scoring well on plain accuracy. Gradient Boosting and XGBoost were fitted with inverse-frequency sample weights, so a misclassified P1, P3 or P4 row costs more during training than a misclassified P2 row, and Random Forest used balanced subsampling for the same reason. Table 3.13's per-class figures, rather than plain accuracy, are the evidence that this worked.

### 3.6.4 Evaluation

Every metric below is measured on the 10,268-row holdout, which no model saw during training. The three models' per-class precision, recall and F1 are given in Table 3.13.

<p class="table-caption">Table 3.13 Per-class precision, recall and F1 on the holdout</p>

| Class | Support | Gradient Boosting P / R / F1 | XGBoost P / R / F1 | Random Forest P / R / F1 |
| --- | --- | --- | --- | --- |
| P1 | 1,161 | 0.989 / 0.962 / 0.976 | 0.986 / 0.963 / 0.974 | 0.968 / 0.964 / 0.966 |
| P2 | 6,440 | 1.000 / 1.000 / 1.000 | 1.000 / 1.000 / 1.000 | 0.986 / 1.000 / 0.993 |
| P3 | 1,491 | 0.971 / 0.991 / 0.981 | 0.972 / 0.989 / 0.980 | 0.994 / 0.936 / 0.964 |
| P4 | 1,176 | 0.999 / 1.000 / 1.000 | 0.999 / 1.000 / 1.000 | 0.999 / 1.000 / 1.000 |

![Figure 3.13 Per-class F1 score by model, holdout sample](../assets/charts/fig-3-13-cibil-per-class-f1.png)

A single approval cutoff and a two-outcome cost matrix, as used for a binary good/bad decision, do not carry over to a four-class label; the per-class breakdown above is what shows where each model is weaker, rather than a single cutoff curve. Random Forest's lower P3 recall (0.936) is its main shortfall against the two boosted models.

### 3.6.5 Explaining Individual Scores

The German Credit phase of this project explained each prediction with a Saabas decomposition that attributed a boosted model's margin to individual features. That method is specific to a single boosted margin and does not extend cleanly to a four-class softmax output, and it has not been ported to the CIBIL models: the live Assess page reports each model's predicted class and class probabilities, but not a per-feature contribution breakdown. A feature-attribution view for the multiclass models is listed as future work in Chapter 5.

### 3.6.6 Deploying Three Models for Cross-Verification

`POST /api/predict-cibil` scores the same applicant against the exported Gradient Boosting, XGBoost and Random Forest artifacts in one request and returns all three results together, so a user sees whether three independently trained models actually agree rather than one model's self-reported accuracy. Gradient Boosting and XGBoost are scored as additive boosting with a softmax over the four classes' margins; Random Forest averages each tree's leaf class-probabilities. XGBoost's trees are walked with a strict less-than at the split threshold rather than scikit-learn's less-than-or-equal, the same routing difference documented for the German Credit phase of this project, since XGBoost's histogram splitter places thresholds on real data values and ties at the boundary are common. Table 3.11 (§3.6.2) already gives the real holdout metrics for all three deployed models; agreement between them is context, not proof of fairness or correctness, since all three are trained on the same data and the same label.
