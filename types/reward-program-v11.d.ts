/**
 * Malaysia Card Rewards — TypeScript Definitions (Opt-in Schema v1.1.0 REWARD_PROGRAM)
 * Source: https://github.com/wbtan7/malaysia-card-rewards
 */

export type AvailabilityV11 = "PUBLIC" | "INVITATION_ONLY" | "UNKNOWN";
export type ChannelV11 = "IN_STORE" | "ONLINE" | "IN_APP";
export type PaymentRouteV11 =
  | "PHYSICAL_CARD"
  | "DEVICE_WALLET"
  | "QR"
  | "DIRECT_CARD"
  | "STANDING_INSTRUCTION"
  | "OTHER";
export type RewardUnitV11 = "MYR_SEN" | "POINT" | "MILE";
export type CapBasisV11 = "ELIGIBLE_SPEND" | "REWARD";
export type PeriodV11 = "CALENDAR_MONTH" | "STATEMENT_CYCLE";
export type DateBasisV11 = "TRANSACTION" | "POSTING";
export type CounterScopeV11 = "ACCOUNT" | "CARD";
export type GroupEvaluationV11 = "FIRST_MATCH" | "ADD_MATCHES";
export type DeferredReasonV11 = "MEMBERSHIP_ACCRUAL" | "UNMODELED_ISSUER_TERMS";

export interface MatchPredicateV11 {
  mccIn?: number[];
  mccNotIn?: number[];
  merchantKeyIn?: string[];
  merchantKeyNotIn?: string[];
  originalCurrencyIn?: string[];
  originalCurrencyNotIn?: string[];
  merchantCountryIn?: string[];
  merchantCountryNotIn?: string[];
  channelIn?: ChannelV11[];
  channelNotIn?: ChannelV11[];
  paymentRouteIn?: PaymentRouteV11[];
  paymentRouteNotIn?: PaymentRouteV11[];
  isRecurring?: boolean;
}

export interface CapSpecV11 {
  key: string;
  basis: CapBasisV11;
  limit: number;
  unit: RewardUnitV11;
  period: PeriodV11;
  dateBasis: DateBasisV11;
  scope: CounterScopeV11;
}

export interface QualifyingSpendV11 {
  key: string;
  minimumSen: number;
  match: MatchPredicateV11;
  period: PeriodV11;
  dateBasis: DateBasisV11;
  scope: CounterScopeV11;
}

export interface AwardSpecV11 {
  units: number;
  perSpendSen: number;
  spendIncrementSen?: number;
  rewardIncrement?: number;
}

export interface EffectiveWindowV11 {
  dateBasis: DateBasisV11;
  from: string;
  through: string;
}

export interface RewardRuleV11 {
  id: string;
  match: MatchPredicateV11;
  award: AwardSpecV11;
  minPurchaseSen?: number;
  cap?: CapSpecV11;
  qualifyingSpendKey?: string;
  effective?: EffectiveWindowV11;
}

export interface RewardGroupV11 {
  id: string;
  unit: RewardUnitV11;
  evaluation: GroupEvaluationV11;
  rules: RewardRuleV11[];
}

export interface DeferredBenefitV11 {
  id: string;
  reason: DeferredReasonV11;
}

export interface RewardProgramV11 {
  schemaVersion: "1.1.0";
  kind: "REWARD_PROGRAM";
  cardId: string;
  availability: AvailabilityV11;
  qualifyingSpend?: QualifyingSpendV11[];
  rewardGroups: RewardGroupV11[];
  deferredBenefits?: DeferredBenefitV11[];
}

export interface RewardProgramCatalogV11 {
  $schema?: string;
  schemaVersion: "1.1.0";
  kind: "REWARD_PROGRAM_CATALOG";
  generatedAt: string;
  programCount: number;
  programs: RewardProgramV11[];
}
