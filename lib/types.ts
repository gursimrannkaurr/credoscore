// Shared types between the frontend and the two Python endpoints.
// Keep these in sync with api/predict.py and api/portfolio.py by hand, // the project is intentionally small enough that a generated client would
// be more ceremony than the two request shapes are worth.

export type JobType =
  | "unskilled_nonresident"
  | "unskilled_resident"
  | "skilled"
  | "management";

export type Housing = "rent" | "own" | "free";

export type Purpose =
  | "car_new"
  | "car_used"
  | "furniture_equipment"
  | "radio_tv"
  | "domestic_appliances"
  | "repairs"
  | "education"
  | "retraining"
  | "business"
  | "other";

export type CreditHistory =
  | "no_credits"
  | "all_paid"
  | "paid_duly"
  | "delayed_past"
  | "critical";

export type CheckingStatus =
  | "less_than_0"
  | "0_to_200"
  | "200_or_more"
  | "none";

export type SavingsStatus =
  | "under_100"
  | "100_to_500"
  | "500_to_1000"
  | "over_1000"
  | "none";

export type PersonalStatusSex =
  | "male_divorced_separated"
  | "female_divorced_separated_married"
  | "male_single"
  | "male_married_widowed"
  | "female_single";

export interface PredictRequest {
  age: number;
  employment_years: number;
  job_type: JobType;
  housing: Housing;
  monthly_income: number;
  loan_amount: number;
  duration_months: number;
  purpose: Purpose;
  credit_history: CreditHistory;
  checking_status: CheckingStatus;
  savings_status: SavingsStatus;
  personal_status_sex: PersonalStatusSex;
  existing_credits: number;
}

// Current Indian bank/CIBIL demo predicts Approved_Flag priority tiers (P1–P4).
// These are deliberately separate from PredictRequest's German default target.
export interface CibilAssessmentRequest {
  age: number;
  monthly_income: number;
  employer_months: number;
  credit_score: number;
  total_trades: number;
  active_trades: number;
  missed_payments: number;
  delinquency_events: number;
  recent_dpd_30_plus: number;
  recent_delinquency_12m: number;
  personal_loan_accounts: number;
  credit_card_utilization: number;
  recent_enquiries_12m: number;
  recent_payment_days: number;
  secured_accounts: number;
  unsecured_accounts: number;
  gender: "M" | "F";
  marital_status: "Married" | "Single";
  education: string;
  recent_product: string;
  first_product: string;
}

export type PriorityClass = "P1" | "P2" | "P3" | "P4";

export interface CibilModelResult {
  priority_class: PriorityClass;
  confidence: number;
  class_probabilities: Record<PriorityClass, number>;
}

export interface CibilDecisionFactor {
  field: string;
  label: string;
  value: number | string;
  contribution: number;
  direction: "positive" | "negative";
  /** Whether this factor reads as good or bad news for THIS applicant's
   * predicted outcome (not just the raw sign of `direction`) — use this,
   * not `direction`, for colouring. */
  tone: "good" | "bad";
  /** One-line plain-language reason this factor matters to the assessment. */
  note: string;
}

export interface CibilDecision {
  score: number; // 0-100, higher is better (combined P1+P2 probability mass from Gradient Boosting)
  band: "approve" | "review" | "decline";
  color: "good" | "medium" | "high";
  headline: string;
  predicted_class: PriorityClass;
  factors: CibilDecisionFactor[];
  suggestions: string[];
  strengths: string[];
}

export interface CibilCompareResponse {
  gradient_boosting: CibilModelResult;
  xgboost: CibilModelResult;
  random_forest: CibilModelResult;
  decision: CibilDecision;
  fairness: {
    gender: "M" | "F";
    marital_status: "Married" | "Single";
    current_priority: PriorityClass;
    other_gender_priority: PriorityClass;
    other_marital_priority: PriorityClass;
    sensitive_features_used_for_scoring: false;
    test_group_audit: Record<string, Record<string, { count: number; priority_distribution: Record<PriorityClass, number> }>>;
  };
  label: "Approved_Flag";
  meaning: "historical_bank_priority_tier";
}

export type RiskBand = "low" | "medium" | "high";

export type Decision =
  | "approve"
  | "approve_with_conditions"
  | "refer_for_review"
  | "decline";

export interface Contribution {
  feature: string;
  label: string;
  value: string | number;
  contribution: number;
}

export interface PredictResponse {
  probability_of_default: number;
  risk_band: RiskBand;
  score: number;
  decision: Decision;
  cutoff: number;
  contributions: Contribution[];
  base_rate: number;
  model_version: string;
}

export interface CompareModelResult {
  probability_of_default: number;
  risk_band: RiskBand;
  score: number;
  decision: Decision;
  cutoff: number;
  model_version: string;
  contributions?: Contribution[];
  base_rate?: number;
}

export interface CompareResponse {
  gradient_boosting: CompareModelResult;
  xgboost: CompareModelResult;
  random_forest: CompareModelResult;
  cutoff: number;
}

export interface ApiError {
  error: string;
  message: string;
}

export interface DecileRow {
  decile: number;
  count: number;
  mean_predicted_pd: number;
  observed_default_rate: number;
}

export interface SegmentRow {
  segment: string | number;
  count: number;
  default_rate: number;
  mean_predicted_pd: number;
}

export interface CutoffPoint {
  cutoff: number;
  approval_rate: number;
  approved_bad_rate: number;
}

export interface RocPoint {
  fpr: number;
  tpr: number;
}

export interface CalibrationBin {
  bin_start: number;
  bin_end: number;
  count: number;
  mean_predicted: number;
  observed_rate: number;
}

export interface ModelMetrics {
  roc_auc: number;
  pr_auc: number;
  ks_statistic: number;
  brier_score: number;
}

export interface FeatureImportanceRow {
  feature: string;
  label: string;
  importance: number;
}

export interface BenchmarkEntry {
  roc_auc_mean: number;
  roc_auc_std?: number;
  pr_auc_mean?: number;
  pr_auc_std?: number;
  params?: Record<string, number | string>;
}

export interface PortfolioResponse {
  total_applicants: number;
  base_default_rate: number;
  band_counts: Record<RiskBand, number>;
  deciles: DecileRow[];
  segments: {
    purpose: SegmentRow[];
    employment_years: SegmentRow[];
    housing: SegmentRow[];
    job_type: SegmentRow[];
  };
  cutoff_curve: CutoffPoint[];
  roc_curve: RocPoint[];
  calibration: CalibrationBin[];
  metrics: ModelMetrics;
  benchmark: Record<string, BenchmarkEntry>;
  feature_importance: FeatureImportanceRow[];
  cost_matrix: {
    false_negative_cost: number;
    false_positive_cost: number;
    note: string;
  };
}
