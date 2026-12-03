/**
 * Malaysia Card Rewards — TypeScript Definitions (Schema v1.0.0)
 * Source: https://github.com/wbtan7/malaysia-card-rewards
 */

export type CardType = "CREDIT" | "DEBIT" | "PREPAID";
export type CardNetwork = "VISA" | "MASTERCARD" | "AMEX" | "UNIONPAY" | "MYDEBIT";
export type CycleType = "STATEMENT" | "CALENDAR" | "CAMPAIGN";
export type TierBasis = "CYCLE_SPEND" | "STATEMENT_BALANCE";
export type RewardUnit = "CASHBACK" | "POINTS" | "MILES";
export type DayOfWeek = "MON" | "TUE" | "WED" | "THU" | "FRI" | "SAT" | "SUN";

export type CategoryKey =
  | "DINING"
  | "GROCERIES"
  | "PHARMACY"
  | "CONVENIENCE"
  | "PETROL"
  | "EWALLET"
  | "ONLINE"
  | "OVERSEAS"
  | "CONTACTLESS"
  | "TRAVEL"
  | "INSURANCE"
  | "PARKING"
  | "TRANSPORT"
  | "RETAIL"
  | "OTHER";

export interface PointsSpec {
  pointName: string;
  pointsPerMyr: number;
  lowerTierPointsPerMyr?: number;
  assumedMyrPerPoint: number;
}

export interface ChannelConstraints {
  contactlessOnly?: boolean;
  physicalPosOnly?: boolean;
  onlineOnly?: boolean;
  overseasOnly?: boolean;
}

export interface RewardRule {
  categoryKey: CategoryKey;
  categoryName: string;
  ratePercent: number;
  rewardUnit?: RewardUnit;
  pointsSpec?: PointsSpec;
  monthlyCap?: number;
  sharedCapGroup?: string | null;
  matchAllRetail?: boolean;
  minTxAmount?: number;
  minCycleSpend?: number;
  lowerTierRate?: number;
  weekdayRate?: number | null;
  daysOfWeek?: DayOfWeek[];
  isMarginalTier?: boolean;
  tierSpendByCategory?: boolean;
  maxRedemptionsPerCycle?: number;
  validFrom?: string | null;
  validUntil?: string | null;
  channels?: ChannelConstraints;
  mccInclude?: string[];
  mccExclude?: string[];
  merchantsInclude?: string[];
  merchantsExclude?: string[];
  requiresApp?: boolean;
  appPackageName?: string | null;
}

export interface CardSource {
  url: string;
  notes?: string;
  lastVerified: string;
  contentHash?: string | null;
}

export interface CardSpec {
  $schema?: string;
  schemaVersion: string;
  id: string;
  cardName: string;
  issuer: string;
  issuerId: string;
  cardType: CardType;
  network: CardNetwork;
  currency: "MYR";
  colorHex?: string;
  cycle: CycleType;
  tierBasis?: TierBasis;
  minMonthlySpend?: number;
  maxMonthlyCashbackCap?: number;
  fxFeePercent?: number;
  searchAliases?: string[];
  notes?: string;
  rules: RewardRule[];
  sources: CardSource[];
}

export interface CardCatalog {
  $schema?: string;
  schemaVersion: string;
  generatedAt: string;
  cardCount: number;
  cards: CardSpec[];
}
