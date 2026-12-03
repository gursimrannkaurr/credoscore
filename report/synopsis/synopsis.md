<section class="front-page synopsis-cover">

<p class="institute">SRI GURU TEG BAHADUR INSTITUTE OF<br>MANAGEMENT AND INFORMATION TECHNOLOGY</p>

<p class="dept">Department of BCA</p>

<p class="synopsis-label">SYNOPSIS REPORT</p>

<p class="on-label">ON</p>

<p class="brand-name">CREDOSCORE</p>

<p class="proj-title"><span class="quote">&ldquo;</span>LOAN DEFAULT RISK PREDICTOR<span class="quote">&rdquo;</span></p>

<p class="submitted-note">Submitted in partial fulfilment of the requirement for<br><span class="str-line">Software Training Report (STR), BCA &ndash; Vth Semester</span></p>

<div class="cover-two-col">
<div class="col">

<p class="label">Submitted by:</p>

<p class="name">GURSIMRAN KAUR</p>

<p class="detail">Roll No.: 02490202024</p>

<p class="detail">Section: BCA 5A</p>

</div>
<div class="col">

<p class="label">Under the Guidance of:</p>

<p class="detail">Coordinator: <span class="name">Ms. Nehu Gumber</span></p>

<p class="detail">HOD (BCA): Dr. Raj Kumar</p>

</div>
</div>

</section>

<section class="synopsis-body page-start">

<p class="front-title">CERTIFICATE</p>

<figure class="cert-figure"><img src="../assets/brand/company-certificate.png" alt="Scanned company certificate of completion issued by GRAStech to Gursimran Kaur"></figure>

</section>

<section class="synopsis-body page-start">

## A. Title of the Project

**Loan Default Risk Predictor: An Explainable Machine Learning Web Application for Credit Risk Assessment.**

Loan default is a common problem for any lender that extends unsecured credit, and the decision to approve, decline or place conditions on an application has to be made from the information on hand, at the time of application, in a way that is consistent across officers and defensible afterwards. CredoScore is a web application that classifies an Indian bank applicant's credit profile into one of four historical priority tiers (P1 to P4) using three trained models (Gradient Boosting, XGBoost and Random Forest) and shows each model's predicted class and class probabilities, alongside a fairness check that keeps gender and marital status out of scoring entirely. The project was undertaken to study whether historical application data can be used to replace an inconsistent, unexplained decision with a consistent, cross-verified classification.

## B. Statement about the Problem

A lender approving an unsecured loan cannot know, at the time of the decision, whether the applicant will eventually repay or default; that outcome is settled only months or years later. Left to individual judgement, two applicants with a similar credit history can receive different outcomes depending on who reviews the file, and the reasoning behind a decline is rarely written down in a form the applicant can be shown. A missed default and a wrongly declined applicant also carry different costs to the lender, and few manual or automated processes make that difference explicit. The problem addressed by this project is therefore whether an applicant's loan, employment and credit-history details can be used to compute a calibrated probability of default, a lending recommendation and a factor-by-factor reason for that recommendation, in a way a loan officer can defend and an applicant can understand.

## C. Why the Particular Topic is Chosen? (Present State of the Art)

The topic was chosen for the following reasons:

- Credit risk assessment is a practical, widely studied problem across lending and fintech, and a real, publicly mirrored Indian bank and CIBIL bureau dataset exists to build and benchmark a model against.
- Machine learning models can capture interactions between an applicant's attributes that a simple weighted scorecard cannot.
- Three tree-ensemble families, Gradient Boosting, XGBoost and Random Forest, were trained and compared together, rather than deploying a single model's self-reported accuracy, so a user can see whether three independently trained models agree.
- The project exercises the complete life cycle of an applied machine learning product: joining and cleaning raw workbooks, feature engineering, multiclass model benchmarking, model export, a dependency-free production API, a front end, and testing, giving broad practical exposure within a single six-week internship.

## D. Objective and Scope of the Project

### Objectives

1. To collect the twenty-two numeric and categorical applicant and bureau fields needed to classify a credit profile, with client-side and server-side validation.
2. To train Gradient Boosting, XGBoost and Random Forest on the same Indian bank and CIBIL data, deploy all three to production, and score them together on every request so a user can compare their results.
3. To return, for every scored applicant, each model's predicted historical priority class (P1 to P4) and its class probabilities.
4. To keep gender and marital status out of every model's feature matrix, and report their historical priority mix on a holdout sample as a fairness check rather than using them to score.
5. To deploy the system on a free hosting platform so that it can be accessed publicly through a web link, without a heavy machine learning runtime at request time.

### Scope

The project covers capturing the twenty-two fields shared by all three models and validating them on both the browser and the server, scoring an applicant and returning each model's predicted priority class and class probabilities, and a fairness what-if that reports the holdout's historical priority mix by gender and marital status without changing the submitted score. Using the tool for real lending decisions, a formal fairness audit, user accounts and retraining the model from within the interface are outside the present scope and are listed as future scope below.

## E. Analysis, Design, Development &amp; Testing Methodology

### 1. Analysis

The dataset used is the Leading Indian Bank and CIBIL Real-World Dataset, two workbooks joined one-to-one on an applicant identifier into 51,336 rows. Twenty-two fields were retained for scoring: nineteen numeric (age, net monthly income, time with current employer, CIBIL score, total and active trade lines, missed-payment and delinquency counts, days since recent payment, personal-loan accounts, credit-card utilisation, recent enquiries, secured and unsecured accounts, and three derived ratio features) and three categorical (education, most recent product enquiry, first product enquiry). Gender and marital status were excluded from the feature matrix as protected attributes, and the applicant identifier is dropped after the join.

### 2. Design &ndash; Data Preprocessing

The three categorical fields were one-hot encoded into 19 columns and the nineteen numeric fields were passed through unscaled, since tree-based models do not require feature scaling; together with a missing-value indicator column for each of the three numeric fields that had gaps in training, this gives a 41-column feature vector. Three engineered ratio features were added (active-account share, missed-payment rate and unsecured-account share), and the source's -99999 missing-value marker was converted to a true missing value and filled with the training median or most common value. The data was split for evaluation using a stratified 80/20 holdout with a fixed random seed, so every model was evaluated on the same unseen rows.

### System Design

The browser submits one applicant to `POST /api/predict-compare`. The server validates and encodes the input once, then scores the three JSON model artifacts. It returns separate model results rather than averaging them into a new ensemble. `POST /api/predict` remains available for the primary model; `GET /api/portfolio` serves aggregate analytics. No applicant records are stored.

![Figure E.1 Three-layer architecture with a separate offline training path](../assets/figures/fig-3-1-architecture.svg)

![Figure E.2 Three-model scoring and comparison workflow](../assets/figures/fig-synopsis-model-comparison.svg)

The officer assesses an applicant and examines the drivers; an analyst explores portfolio risk; a maintainer retrains and exports the models offline. Drawn actors and oval use cases identify these roles.

![Figure E.3 Actors and use cases of the system](../assets/figures/fig-3-6-usecase.svg)

The following conceptual entity diagram describes the in-memory request and response objects, not persisted database tables. One application receives one prediction from each model. Contributions are available for the boosting models; the Random Forest result has no contribution list.

![Figure E.4 Conceptual entities and model-prediction relationships](../assets/figures/fig-3-3-erd.svg)

<div class="synopsis-process-pair">

![Figure E.5 Offline training and export process](../assets/figures/fig-3-7-training-flow.svg)

![Figure E.6 Validation and live assessment process](../assets/figures/fig-3-8-predict-flow.svg)

</div>

![Figure E.7 Simplified API request and response sequence](../assets/figures/fig-3-predict-sequence.svg)

### 3. Development &ndash; Model Building

Gradient Boosting, XGBoost and Random Forest were each trained on the same stratified 80/20 split (41,068 training rows, 10,268 held out, seed 42) to predict the four-class `Approved_Flag` priority label. Gradient Boosting and XGBoost were fitted with inverse-frequency sample weights and Random Forest with balanced subsampling, since the P2 class makes up well over half the rows. A single probability cutoff and a two-outcome cost matrix, meaningful for a binary decision, do not apply to a four-class label; per-class precision and recall are used instead to judge each model.

Every scored applicant is checked against all three separately trained model families at once (`POST /api/predict-cibil`). XGBoost reuses the same additive tree-walking function as Gradient Boosting, since both are log-odds boosting with a softmax over the four classes; the only real engineering wrinkle, carried over from an earlier phase of this project, is that XGBoost's histogram splitter places thresholds exactly on real data values, so it needs a strict "less than" comparison where Gradient Boosting uses "less than or equal to". Random Forest combines its trees by averaging predicted leaf class-probabilities instead of additive boosting. On the 10,268-row holdout, Gradient Boosting reached an accuracy of 0.9944 and macro F1 of 0.9891, XGBoost 0.9942 and 0.9885, and Random Forest 0.9866 and 0.9806. These figures measure how well each model reproduces the bank's own historical priority label on a random holdout of the same source, not a verified ability to predict a future repayment outcome.

<p class="table-caption">Table 1 Deployed model comparison (holdout evaluation)</p>

| Model | Accuracy | Macro F1 | Role in the interface |
| --- | --- | --- | --- |
| Gradient Boosting | 0.9944 | 0.9891 | Primary result, priority class and class probabilities |
| XGBoost | 0.9942 | 0.9885 | Comparison priority class and class probabilities |
| Random Forest | 0.9866 | 0.9806 | Comparison priority class and class probabilities |

All three models are trained on the same dataset and share the same input features; agreement between them is a consistency check, not evidence of fairness or correctness.

### 4. Testing

A dedicated test suite was built and executed against the project's earlier, UCI German Credit binary-classification pipeline: 62 passing test cases covering model fidelity, API validation, model quality and the interface. That suite is documented in full in Chapter 4 of the main report. It predates the pivot to the Indian Bank and CIBIL dataset described above, and a CIBIL-specific re-run against `/api/predict-cibil` is listed as future work below. The export step for the current CIBIL models does include its own parity check between the hand-written scoring function and the original fitted pipeline, run before each exported artifact is accepted.

## F. Hardware and Software Used

<p class="table-caption">Table 2 Hardware and software used</p>

| Category | Details |
| --- | --- |
| Operating System | Windows |
| Programming Languages | TypeScript, Python |
| Front-End Framework | Next.js, React, Tailwind CSS |
| Back-End Runtime | Python standard library (dependency-free serverless function) |
| IDE / Platform | Visual Studio Code |
| Model Training Libraries | pandas, numpy, scikit-learn, XGBoost, matplotlib, Jupyter |
| Deployment Platform | Vercel (serverless functions) |
| Hardware | Standard personal computer; no specialised or GPU hardware required |

## G. Testing Technologies Used

- A stratified 80/20 holdout, used identically for all three models so the benchmark is fair.
- A parity check confirming the hand-written scoring function reproduces the fitted scikit-learn/XGBoost pipeline's output.
- Per-class precision, recall and F1 on the holdout, used in place of a binary quality gate that does not apply to a four-class label.
- An earlier API validation and robustness test suite, covering missing fields, out-of-range values and unknown categories, run against the project's prior binary-classification API; a CIBIL-specific equivalent is listed as future work.
- Manual testing of the web interface across the assessment workbench.

## H. What Contribution / Value Addition Would the Project Make

- It explains every score factor by factor, rather than returning only a yes-or-no decision, so a loan officer can see exactly why an applicant was scored the way they were.
- It lets a user see the cost trade-off of moving the approval cutoff, instead of fixing a single threshold that cannot be inspected or adjusted.
- It compares calibrated default-probability estimates across three model families, while retaining a visible explanation of the primary model's result.
- It exports three fitted model artifacts and a separate portfolio artifact, which the dependency-free Python functions read without loading the original training libraries.
- It demonstrates a deployment pattern that needs no heavy machine learning runtime at request time, keeping the production function well within a serverless platform's size limit.

## I. Limitations / Constraints of the Project

- The reported accuracy and macro F1 measure the model reproducing the bank's own historical priority label on a random holdout of the same source; they do not establish that the model predicts a future, independently verified repayment outcome.
- No formal fairness audit or proxy-discrimination analysis was carried out beyond excluding gender and marital status directly from the feature matrix.
- There is no single approval cutoff for a four-class label, so the cutoff-based cost analysis used in an earlier phase of this project does not apply here.
- The P2 class makes up well over half the data; class weighting reduces but does not eliminate the effect of this imbalance on the rarer classes.
- The deployed function carries no machine learning runtime, so the model cannot be retrained or monitored for drift from the production environment itself.

## J. Conclusion, Future Scope for Modification

CredoScore meets the objectives it set out to achieve. On the 10,268-row holdout, Gradient Boosting reached an accuracy of 0.9944 and a macro F1 of 0.9891, ahead of XGBoost (0.9942, 0.9885) and Random Forest (0.9866, 0.9806). These figures measure how well the models reproduce the bank's own historical priority label on a random holdout of the same source, and should not be read as a verified ability to predict a future repayment outcome. Gender and marital status are excluded from every model's feature matrix; no formal fairness audit has been conducted. The three-model interface makes agreement and disagreement between independently trained models visible. The project demonstrates that a real bank and bureau dataset can be turned into a cross-verified, cheaply deployable credit-priority classification tool.

Future scope for modification includes:

- Temporal or external validation against a clearly defined, independently observed repayment outcome, rather than the historical label alone.
- A formal fairness audit of gender and marital status as potential proxies encoded in the retained fields.
- A feature-attribution view for the three multiclass models.
- A full re-run of the test suite against the CIBIL pipeline and `/api/predict-cibil`.
- Model monitoring in production, with drift detection across all three deployed models.
- Batch scoring through a CSV upload, so a lender could score a whole book of applicants in one pass.

## K. References and Bibliography

1. Leading Indian Bank and CIBIL Real-World Dataset, a public dataset included locally in this project's repository as `data/case_study1.csv` and `data/case_study2.csv`. The sole training and evaluation data for all three deployed models.
1. Hofmann, H. Statlog (German Credit Data). UCI Machine Learning Repository, 1994. https://archive.ics.uci.edu/dataset/144/statlog+german+credit+data. Used for an earlier, binary default-classification phase of this project, superseded by the dataset above.
1. Friedman, J. H. Greedy function approximation: a gradient boosting machine. *Annals of Statistics*, 29(5), 2001. The algorithm behind the deployed, tuned Gradient Boosting model.
1. Breiman, L. Random Forests. *Machine Learning*, 45, 2001. The algorithm behind the deployed Random Forest model.
1. Chen, T. and Guestrin, C. XGBoost: A Scalable Tree Boosting System. Proceedings of KDD, 2016. The algorithm behind the deployed XGBoost model.
1. Siddiqi, N. *Credit Risk Scorecards: Developing and Implementing Intelligent Credit Scoring*. Wiley, 2006.
1. Scikit-learn developers. Scikit-learn User Guide. https://scikit-learn.org/stable/user_guide.html. Used for data preparation, the benchmarked estimators, and the Platt scaling calibration step.
1. XGBoost developers. XGBoost Documentation. https://xgboost.readthedocs.io. Used to train the XGBoost candidate and to export its trees into the dependency-free JSON artifact.
1. SHAP developers. SHAP Documentation. https://shap.readthedocs.io. Used for the TreeSHAP cross-check in the test suite.
1. Vercel Inc. Next.js Documentation. https://nextjs.org/docs

</section>

<section class="synopsis-body page-start">

## CURRENT APPLICATION SCREENS

These are fresh captures from the live deployed application at `https://credoscore-gk.vercel.app`, taken after the pivot to the Indian Bank and CIBIL dataset described above.

<div class="synopsis-screen">

![Figure S.1 Brief landing page: dataset, task and model summary](../assets/screens/fresh/cibil-landing.png)

</div>

<div class="synopsis-screen">

![Figure S.2 Assess page introduction and the start of the application form](../assets/screens/fresh/cibil-assess-intro.png)

</div>

<div class="synopsis-screen">

![Figure S.3 Applicant and credit profile fields, with the model-outputs and feature-extraction panels](../assets/screens/fresh/cibil-assessment-result.png)

</div>

<div class="synopsis-screen">

![Figure S.4 Other credit activity, the fairness check fields, and the classification result](../assets/screens/fresh/cibil-fairness-and-features.png)

</div>

</section>

<section class="synopsis-body page-start">

## CURRENT FRONTEND CODE

The actual form submission handler validates the fields and calls `predictCompare`, which sends the request to `/api/predict-compare`. It then displays the three-model response or a field-level error.

```tsx
async function handleSubmit(e: React.FormEvent) {
    e.preventDefault();
    const found = validate(form);
    if (Object.keys(found).length) {
      setErrors(found);
      document.getElementById(Object.keys(found)[0])?.focus();
      return;
    }
    setLoading(true);
    onStart();
    try {
      onResult(await predictCompare(toPayload(form)));
    } catch (err) {
      const message = err instanceof ApiRequestError ? err.message : "Something went wrong while scoring.";
      const field = err instanceof ApiRequestError && err.field in form ? (err.field as keyof PredictRequest) : "form";
      setErrors({ [field]: message });
      if (field !== "form") document.getElementById(field)?.focus();
      onError(message);
    } finally {
      setLoading(false);
    }
  }
```

## CURRENT BACKEND CODE

The current comparison function validates and encodes once, then applies the appropriate scorer to each exported model. Random Forest averages leaf probabilities; the boosting models accumulate tree margins.

```python
def predict_compare(payload: dict[str, Any]) -> dict[str, Any]:
    gb_model = load_model(GB_PATH)
    # All three models share the identical 12 input fields and 37-column
    # vector, so validation only needs to run once, against GB's
    # categories/bounds.
    cleaned = validate_and_extract(payload, gb_model)
    vector = build_vector(cleaned, gb_model)

    xgb_model = load_model(XGB_PATH)
    rf_model = load_model(RF_PATH)

    return {
        "gradient_boosting": _additive_result(vector, gb_model, cleaned),
        "xgboost": _additive_result(vector, xgb_model, cleaned),
        "random_forest": _forest_result(vector, rf_model),
        "cutoff": gb_model["cutoff"],
    }
```

</section>
