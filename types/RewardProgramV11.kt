/**
 * Malaysia Card Rewards — Kotlin Data Models (Opt-in Schema v1.1.0 REWARD_PROGRAM)
 * Source: https://github.com/wbtan7/malaysia-card-rewards
 *
 * Consumers MUST verify both schemaVersion == "1.1.0" and kind == "REWARD_PROGRAM"
 * (or "REWARD_PROGRAM_CATALOG" for the compiled bundle) before interpreting.
 */
package my.cardrewards.catalog.v11

enum class AvailabilityV11 { PUBLIC, INVITATION_ONLY, UNKNOWN }
enum class ChannelV11 { IN_STORE, ONLINE, IN_APP }
enum class PaymentRouteV11 { PHYSICAL_CARD, DEVICE_WALLET, QR, DIRECT_CARD, STANDING_INSTRUCTION, OTHER }
enum class RewardUnitV11 { MYR_SEN, POINT, MILE }
enum class CapBasisV11 { ELIGIBLE_SPEND, REWARD }
enum class PeriodV11 { CALENDAR_MONTH, STATEMENT_CYCLE }
enum class DateBasisV11 { TRANSACTION, POSTING }
enum class CounterScopeV11 { ACCOUNT, CARD }
enum class GroupEvaluationV11 { FIRST_MATCH, ADD_MATCHES }
enum class DeferredReasonV11 { MEMBERSHIP_ACCRUAL, UNMODELED_ISSUER_TERMS }

data class MatchPredicateV11(
    val mccIn: List<Int>? = null,
    val mccNotIn: List<Int>? = null,
    val merchantKeyIn: List<String>? = null,
    val merchantKeyNotIn: List<String>? = null,
    val originalCurrencyIn: List<String>? = null,
    val originalCurrencyNotIn: List<String>? = null,
    val merchantCountryIn: List<String>? = null,
    val merchantCountryNotIn: List<String>? = null,
    val channelIn: List<ChannelV11>? = null,
    val channelNotIn: List<ChannelV11>? = null,
    val paymentRouteIn: List<PaymentRouteV11>? = null,
    val paymentRouteNotIn: List<PaymentRouteV11>? = null,
    val isRecurring: Boolean? = null
)

data class CapSpecV11(
    val key: String,
    val basis: CapBasisV11,
    val limit: Long,
    val unit: RewardUnitV11,
    val period: PeriodV11,
    val dateBasis: DateBasisV11,
    val scope: CounterScopeV11
)

data class QualifyingSpendV11(
    val key: String,
    val minimumSen: Long,
    val match: MatchPredicateV11,
    val period: PeriodV11,
    val dateBasis: DateBasisV11,
    val scope: CounterScopeV11
)

data class AwardSpecV11(
    val units: Long,
    val perSpendSen: Long,
    val spendIncrementSen: Long = 1L,
    val rewardIncrement: Long = 1L
)

data class EffectiveWindowV11(
    val dateBasis: DateBasisV11,
    val from: String,
    val through: String
)

data class RewardRuleV11(
    val id: String,
    val match: MatchPredicateV11,
    val award: AwardSpecV11,
    val minPurchaseSen: Long = 0L,
    val cap: CapSpecV11? = null,
    val qualifyingSpendKey: String? = null,
    val effective: EffectiveWindowV11? = null
)

data class RewardGroupV11(
    val id: String,
    val unit: RewardUnitV11,
    val evaluation: GroupEvaluationV11,
    val rules: List<RewardRuleV11>
)

data class DeferredBenefitV11(
    val id: String,
    val reason: DeferredReasonV11
)

data class RewardProgramV11(
    val schemaVersion: String,
    val kind: String,
    val cardId: String,
    val availability: AvailabilityV11,
    val qualifyingSpend: List<QualifyingSpendV11> = emptyList(),
    val rewardGroups: List<RewardGroupV11>,
    val deferredBenefits: List<DeferredBenefitV11> = emptyList()
)

data class RewardProgramCatalogV11(
    val schemaVersion: String,
    val kind: String,
    val generatedAt: String,
    val programCount: Int,
    val programs: List<RewardProgramV11>
)
