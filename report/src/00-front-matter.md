<section class="front-page cover">

<p class="b11">A PROJECT REPORT</p>

<p class="b11">ON</p>

<p class="cover-brand">CREDOSCORE</p>

<p class="b12">LOAN DEFAULT RISK PREDICTOR: AN EXPLAINABLE MACHINE<br>LEARNING WEB APPLICATION FOR CREDIT RISK ASSESSMENT</p>

<p class="i10">Submitted in partial fulfilment of the requirements</p>

<p class="i10">for the award of the degree</p>

<p class="b11">OF</p>

<p class="b11">BACHELOR OF COMPUTER APPLICATIONS (BCA)</p>

<p class="b11">To</p>

<p class="b11">GURU GOBIND SINGH INDRAPRASTHA UNIVERSITY, DELHI</p>

<p class="b10">SUBMITTED BY:</p>

<p class="b11">GURSIMRAN KAUR</p>

<p class="b10">02490202024</p>

<p class="r9">UNDER THE SUPERVISION</p>

<p class="r9">OF</p>

<p class="r9">Mrs. Nisha Chaudhary</p>

<p class="r9">(Assistant Professor)</p>

<img class="logo" src="../assets/brand/college-logo.png" alt="Institute logo">

<p class="b11">SRI GURU TEGH BAHADUR INSTITUTE OF MANAGEMENT AND</p>

<p class="b11">INFORMATION TECHNOLOGY</p>

<p class="i9">(24, GT Karnal Rd, Gurdwara Nanak Piao Campus, Kirpal Bagh, Gujranwala Town, New Delhi, Delhi, 110033)</p>

<p class="b9">(2024-2027)</p>

</section>

<section class="front-page">

<p class="front-title">INSTITUTE CERTIFICATE</p>

This is to certify that the Summer Training Report entitled "Loan Default Risk Predictor: An Explainable Machine Learning Web Application for Credit Risk Assessment" is a bonafide work carried out by GURSIMRAN KAUR, Enrolment No. 02490202024, a student of Bachelor of Computer Applications (BCA), Semester V, Section 5A, at Sri Guru Tegh Bahadur Institute of Management and Information Technology, in partial fulfilment of the requirements for the award of the degree of Bachelor of Computer Applications.

The work was carried out under my guidance during the six-week summer training, and to the best of my knowledge it is original and has not been submitted elsewhere for any degree or diploma.

<div class="certificate-signatures">
<div class="certificate-signature">
<p><strong>Signature of the Mentor / Guide</strong></p>
<p><strong>Mrs. Nisha Chaudhary</strong></p>
<p>Assistant Professor</p>
</div>
<div class="certificate-signature">
<p><strong>Signature of the HOD</strong></p>
<p><strong>Dr. Raj Kumar</strong></p>
<p>HOD (BCA)</p>
</div>
</div>

</section>

<section class="front-page">

<p class="front-title">COMPANY'S CERTIFICATE</p>

<figure class="cert-figure"><img src="../assets/brand/company-certificate.png" alt="Scanned company certificate of completion issued by GRAStech to Gursimran Kaur"></figure>

</section>

<section class="front-page">

<p class="front-title">CANDIDATE'S DECLARATION</p>

I, GURSIMRAN KAUR, Enrolment No. 02490202024, a student of BCA, Semester V, Section 5A, Sri Guru Tegh Bahadur Institute of Management and Information Technology, hereby declare that the Summer Training Report entitled "Loan Default Risk Predictor: An Explainable Machine Learning Web Application for Credit Risk Assessment" is my own original work, carried out during the six-week online internship in Machine Learning Using Python at GRAStech, and that it has been written in my own words.

I further declare that this report has not been copied from any book, website or another student, that wherever the work of others has been used it has been acknowledged in the references, and that this report has not been submitted to any other institute or university for the award of any degree or diploma.

<div class="signature">

**Signature**

GURSIMRAN KAUR

Enrolment No.: 02490202024

</div>

</section>

<section class="front-page">

<p class="front-title">ACKNOWLEDGEMENT</p>

I express my sincere gratitude to everyone who helped me to complete my summer training and this report.

First of all, I thank GRAStech, Noida, for giving me the opportunity to learn ML Using Python and for providing a practical learning environment. I am especially thankful to my trainer, Mr. Shubham Singh, for the clear explanations, the patient guidance and the encouragement throughout the training.

I am deeply grateful to my mentor, Mrs. Nisha Chaudhary, for her valuable guidance, regular suggestions and constant support during the preparation of this report and the project. Her feedback helped me to improve my work at every stage.

I also thank Dr. Raj Kumar (HOD) and all the faculty members of the Department of Computer Applications of Sri Guru Tegh Bahadur Institute of Management and Information Technology for giving me the opportunity and the facilities for this training.

Finally, I thank my parents and my friends for their constant motivation and support.

<div class="signature">

GURSIMRAN KAUR

Bachelor of Computer Applications (BCA), BCA 5A

</div>

</section>

<section class="front-page">

<p class="front-title">ABSTRACT</p>

Lenders that extend consumer credit must decide, quickly and consistently, whether an applicant is likely to repay a loan, in a way that is explainable to the applicant and defensible to a regulator. Manual underwriting varies between officers, traditional scorecards struggle to capture non-linear effects among income, loan amount and credit history, and the machine learning models that do capture such effects usually behave as a black box, giving a probability with no reason a loan officer can examine. A missed default and a wrongly declined applicant also carry different costs, and few tools let an institution weigh the two against each other.

CredoScore is a web application, developed during the six-week summer training (an online internship in Machine Learning Using Python at GRAStech), that classifies an Indian bank applicant's credit profile into one of four historical priority tiers and shows how confident each of three trained models is in that classification. A user enters a profile drawn from nineteen numeric and three categorical bureau and applicant fields, plus a gender and marital-status pair kept out of scoring and used only for a fairness check, and receives each model's predicted priority class and its class probabilities.

Gradient Boosting, XGBoost and Random Forest were each trained on the Leading Indian Bank and CIBIL Real-World Dataset, a pair of workbooks totalling 51,336 matched records, to predict the bank's own historical `Approved_Flag` priority label (P1 to P4). On a stratified 10,268-row holdout, Gradient Boosting reached 99.4 percent accuracy and a macro F1 of 0.989; this reflects how well the models reproduce the bank's own historical grouping on a random sample of the same source, not a verified ability to predict a future repayment outcome, and the report states this distinction wherever the figures are shown. The application runs Next.js and React on the front end and dependency-free Python scoring functions on the back end, deployed as Vercel serverless functions.

The report covers the problem formulation, system analysis, system design including the ERD, DFD and use case diagrams, the model's evaluation, testing, implementation, limitations, future scope, and annexures of screen snapshots and source code. The live application is available at https://credoscore-gk.vercel.app.

Keywords: Credit Risk, Credit Priority Classification, Gradient Boosting, XGBoost, Random Forest, Explainable AI, Next.js, Python, Vercel.

</section>

<section class="front-page">

<p class="front-title">LIST OF FIGURES</p>

<div class="lof"></div>

</section>

<section class="front-page">

<p class="front-title">LIST OF TABLES</p>

<div class="lot"></div>

</section>

<section class="front-page">

<p class="front-title">LIST OF ABBREVIATIONS</p>

| Abbreviation | Full Form |
| --- | --- |
| API | Application Programming Interface |
| AUC | Area Under the Curve |
| BCA | Bachelor of Computer Applications |
| CORS | Cross-Origin Resource Sharing |
| CSV | Comma-Separated Values |
| CV | Cross-Validation |
| DFD | Data Flow Diagram |
| DPD | Days Past Due |
| ERD | Entity Relationship Diagram |
| FN | False Negative |
| FP | False Positive |
| GB | Gradient Boosting |
| JSON | JavaScript Object Notation |
| KS | Kolmogorov-Smirnov (statistic) |
| ML | Machine Learning |
| OOF | Out-of-Fold |
| PD | Probability of Default |
| PR-AUC | Precision-Recall Area Under the Curve |
| REST | Representational State Transfer |
| ROC | Receiver Operating Characteristic |
| STR | Summer Training Report |
| UCI | University of California, Irvine |
| UI | User Interface |
| XAI | Explainable Artificial Intelligence |

</section>

<section class="front-page">

<p class="contents-title">C O N T E N T S</p>

<div class="toc"></div>

</section>
