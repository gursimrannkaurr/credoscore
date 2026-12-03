<section class="chapter-opener">
<p class="op-num">CHAPTER 5</p>
<p class="op-title">CONCLUSION AND REFERENCES</p>
<p class="op-lo">Learning Objectives</p>

- Summarise the work done and conclude
- State the limitations of the system
- Suggest future scope for modification
- List references and bibliography

</section>

# CHAPTER 5: CONCLUSION AND REFERENCES

## 5.1 Summary of the Work Done

During the six-week summer training the trainee studied the problem of classifying a loan applicant's credit profile into a bank's historical priority tier and built CredoScore on the Leading Indian Bank and CIBIL Real-World Dataset. The pipeline joins two source workbooks into 51,336 rows, prepares twenty-two usable inputs (nineteen numeric, three categorical), trains Gradient Boosting, XGBoost and Random Forest with class-imbalance weighting on a stratified 80/20 split, and exports three tree ensembles for dependency-free API scoring. The Assess interface compares all three models' predicted priority class and class probabilities, and includes a fairness what-if for gender and marital status. Because those two fields are kept out of the feature matrix entirely, the what-if cannot change the submitted score; it only reports the historical label mix by group on the holdout. The interface makes this limitation clear; no formal fairness audit has been completed.

## 5.2 Conclusion

The application accepts twenty-two scored fields and returns each of three models' predicted historical priority class (P1 to P4) and its class probabilities. On the 10,268-row holdout, Gradient Boosting reached an accuracy of 0.9944 and a macro F1 of 0.9891; XGBoost reached 0.9942 accuracy and 0.9885 macro F1; Random Forest reached 0.9866 accuracy and 0.9806 macro F1. These figures describe how well each model reproduces the bank's own historical `Approved_Flag` label on a random holdout of the same source, not a verified ability to predict a future repayment outcome, and they should not be read as an unqualified success claim. Gender and marital status are excluded from every model's feature matrix; no formal fairness audit has been conducted, so the system is not suitable for real lending decisions.

The project also gave the trainee practical experience across data joining, missing-value handling, feature engineering, model comparison, export and API design. Export checks compare the custom tree walkers with their training libraries. The API remains stateless. The fairness what-if makes the holdout's group-level label mix visible while leaving a formal fairness audit as future work.

## 5.3 Limitations of the System

- The reported accuracy and macro F1 measure the model reproducing the bank's own historical priority label on a random holdout of the same source; they do not establish that the model predicts a future, independently verified repayment outcome.
- Gender and marital status are excluded from the feature matrix as a precaution. No formal fairness or proxy-discrimination audit was carried out, so it is not established whether the retained fields act as a proxy for either excluded attribute.
- The P2 class makes up well over half of the data; class weighting reduces but does not eliminate the effect of this imbalance on the rarer classes, as Table 3.13's per-class figures show.
- The deployed functions carry no machine learning runtime, so retraining requires the separate, offline training pipeline.
- Evaluation is a single stratified 80/20 split; there is no independent, time-separated holdout or live monitoring against actual outcomes after deployment.
- No per-feature contribution breakdown is available for the deployed multiclass models; the path-contribution method used in an earlier phase of this project does not extend to a four-class softmax output.
- There are no officer accounts, login or audit trail; any visitor can run any assessment.
- There is no single approval cutoff for a four-class label, so the approval-rate and cost-trade-off analysis used in an earlier phase of this project does not apply here.

## 5.4 Future Scope for Modification

- Temporal or external validation against a clearly defined, independently observed repayment outcome, rather than the historical label alone.
- A formal fairness audit of gender and marital status as potential proxies encoded in the retained fields.
- A feature-attribution view for the three multiclass models.
- A full re-run of the Chapter 4 test suite against the CIBIL pipeline and `/api/predict-cibil`.
- Model monitoring in production, with drift detection across all three deployed models.
- Batch scoring through a CSV upload, so a lender could score a whole book of applicants in one pass.
- Officer accounts with role-based access and an audit log of every assessment run.

## 5.5 References / Bibliography

The sources drawn on through this report are grouped below by kind: the source dataset and where it was used, the three papers that define the algorithms actually benchmarked and deployed, the one book, and the web documentation consulted while building the application, each noted against the part of the project it supported.

**Dataset**

1. Leading Indian Bank and CIBIL Real-World Dataset, a public dataset included locally in this project's repository as `data/case_study1.csv` and `data/case_study2.csv`. Used as the sole training and evaluation data for all three deployed models (`ml/train_cibil.py`): 51,336 applicants joined from two source tables, cleaned into the twenty-two input fields the application scores on, split 80/20 (stratified, seed 42) for training and the reported holdout metrics.
2. Hofmann, H. Statlog (German Credit Data). UCI Machine Learning Repository, 1994. https://archive.ics.uci.edu/dataset/144/statlog+german+credit+data. Used as the training and evaluation data for an earlier, binary default-classification phase of this project, superseded by the dataset above.

**Papers**

1. Friedman, J. H. Greedy function approximation: a gradient boosting machine. *Annals of Statistics*, 29(5), 2001. The algorithm behind the deployed, tuned Gradient Boosting model.
1. Breiman, L. Random forests. *Machine Learning*, 45(1), 5 to 32, 2001. The algorithm behind the deployed Random Forest model.
1. Chen, T. and Guestrin, C. XGBoost: A Scalable Tree Boosting System. *Proceedings of the 22nd ACM SIGKDD International Conference on Knowledge Discovery and Data Mining* (KDD), 2016. The algorithm behind the deployed XGBoost model.

**Books**

1. Siddiqi, N. *Credit Risk Scorecards: Developing and Implementing Intelligent Credit Scoring*. Wiley, 2006.

**Web sources / documentation**

1. Scikit-learn developers. Scikit-learn User Guide. https://scikit-learn.org/stable/user_guide.html. Used throughout `ml/train.py` for data preparation, the Logistic Regression and Random Forest estimators, and the cross-validation and hyperparameter search tooling; its calibration guide was the practical reference for the Platt scaling step.
1. XGBoost developers. XGBoost Documentation. https://xgboost.readthedocs.io. Used to train the XGBoost candidate and to understand `trees_to_dataframe()`, the method the export step relies on to flatten its trees into the dependency-free JSON artifact.
1. SHAP developers. SHAP Documentation. https://shap.readthedocs.io. Used for the TreeSHAP cross-check in `notebook.ipynb`, which verifies the hand-rolled factor contributions against an independent explanation method.
1. PyMuPDF developers. PyMuPDF Documentation. https://pymupdf.readthedocs.io. Used throughout the report build: stamping page numbers, embedding the scanned company certificate, and correcting text directly inside the literal cover and certificate PDFs.
1. Puppeteer developers. Puppeteer Documentation. https://pptr.dev. Used to render the report's diagrams, charts and code figures to PDF through a headless browser.
1. Mermaid developers. Mermaid Documentation. https://mermaid.js.org. Used for the sequence diagram and several of the report's other figures.
1. Vercel Inc. Next.js Documentation. https://nextjs.org/docs
1. Meta Platforms, Inc. React Documentation. https://react.dev
1. Vercel Inc. Python Runtime Documentation. https://vercel.com/docs/functions/runtimes/python
1. Tailwind Labs Inc. Tailwind CSS Documentation. https://tailwindcss.com/docs
1. Recharts. Recharts Documentation. https://recharts.org
