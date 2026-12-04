/**
 * Malaysia Card Rewards — Kotlin Data Models (Schema v1.1.0)
 * Source: https://github.com/wbtan7/malaysia-card-rewards
 *
 * Compatible with Gson, Moshi, Jackson, or kotlinx.serialization (add @Serializable if using kotlinx).
 */
package my.cardrewards.catalog.v1

enum class CardType { CREDIT, DEBIT, PREPAID }
enum class CardNetwork { VISA, MASTERCARD, AMEX, UNIONPAY, MYDEBIT }
enum class CycleType { STATEMENT, CALENDAR, CAMPAIGN }
enum class TierBasis { CYCLE_SPEND, STATEMENT_BALANCE }
enum class RewardUnit { CASHBACK, POINTS, MILES }
enum class DayOfWeek { MON, TUE, WED, THU, FRI, SAT, SUN }
enum class Availability { PUBLIC, INVITATION_ONLY, UNKNOWN }
enum class CapBasis { REWARD, ELIGIBLE_SPEND }
enum class PaymentRoute {
    PHYSICAL_CARD,
    DEVICE_WALLET,
    QR,
    DIRECT_CARD,
    STANDING_INSTRUCTION,
    OTHER
}

enum class CategoryKey {
    DINING,
    GROCERIES,
    PHARMACY,
    CONVENIENCE,
    PETROL,
    EWALLET,
    ONLINE,
    OVERSEAS,
    CONTACTLESS,
    TRAVEL,
    INSURANCE,
    PARKING,
    TRANSPORT,
    RETAIL,
    OTHER
}

data class PointsSpec(
    val pointName: String,
    val pointsPerMyr: Double,
    val lowerTierPointsPerMyr: Double? = null,
    val assumedMyrPerPoint: Double
)

data class ChannelConstraints(
    val contactlessOnly: Boolean = false,
    val physicalPosOnly: Boolean = false,
    val onlineOnly: Boolean = false,
    val overseasOnly: Boolean = false
)

data class RewardRule(
    val categoryKey: CategoryKey,
    val categoryName: String,
    val ratePercent: Double,
    val rewardUnit: RewardUnit = RewardUnit.CASHBACK,
    val pointsSpec: PointsSpec? = null,
    val monthlyCap: Double = 0.0,
    val capBasis: CapBasis = CapBasis.REWARD,
    val sharedCapGroup: String? = null,
    val matchAllRetail: Boolean = false,
    val minTxAmount: Double = 0.0,
    val minCycleSpend: Double = 0.0,
    val lowerTierRate: Double = 0.0,
    val weekdayRate: Double? = null,
    val daysOfWeek: List<DayOfWeek> = emptyList(),
    val isMarginalTier: Boolean = false,
    val tierSpendByCategory: Boolean = false,
    val maxRedemptionsPerCycle: Int = 0,
    val validFrom: String? = null,
    val validUntil: String? = null,
    val channels: ChannelConstraints = ChannelConstraints(),
    val mccInclude: List<String> = emptyList(),
    val mccExclude: List<String> = emptyList(),
    val merchantsInclude: List<String> = emptyList(),
    val merchantsExclude: List<String> = emptyList(),
    val requiresApp: Boolean = false,
    val appPackageName: String? = null,
    val paymentRoutes: List<PaymentRoute> = emptyList(),
    val paymentRoutesExclude: List<PaymentRoute> = emptyList(),
    val currencyExclude: List<String> = emptyList(),
    val countryExclude: List<String> = emptyList(),
    val spendIncrementMyr: Double? = null,
    val rewardIncrementMyr: Double? = null
)

data class CardSource(
    val url: String,
    val notes: String? = null,
    val lastVerified: String,
    val contentHash: String? = null
)

data class CardSpec(
    val schemaVersion: String,
    val id: String,
    val cardName: String,
    val issuer: String,
    val issuerId: String,
    val cardType: CardType,
    val network: CardNetwork,
    val currency: String = "MYR",
    val availability: Availability = Availability.PUBLIC,
    val colorHex: String? = null,
    val cycle: CycleType,
    val tierBasis: TierBasis = TierBasis.CYCLE_SPEND,
    val minMonthlySpend: Double = 0.0,
    val maxMonthlyCashbackCap: Double = 0.0,
    val fxFeePercent: Double? = null,
    val searchAliases: List<String> = emptyList(),
    val notes: String? = null,
    val rules: List<RewardRule>,
    val sources: List<CardSource>
)

data class CardCatalog(
    val schemaVersion: String,
    val generatedAt: String,
    val cardCount: Int,
    val cards: List<CardSpec>
)
