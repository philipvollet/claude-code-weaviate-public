"""
Tutorial 22: Multi-Tenancy Assessment Tool
==========================================
Determine if multi-tenancy is right for your use case.

Run: python implementation.py
"""

import os
from dataclasses import dataclass
from enum import Enum


class Recommendation(Enum):
    MULTI_TENANCY = "multi_tenancy"
    SINGLE_COLLECTION = "single_collection"
    SEPARATE_COLLECTIONS = "separate_collections"
    SEPARATE_CLUSTERS = "separate_clusters"


@dataclass
class AssessmentResult:
    recommendation: Recommendation
    score: int
    reasons: list[str]
    considerations: list[str]


def assess_multi_tenancy_fit(
    num_customers: int,
    data_isolation_required: bool,
    same_schema_all_customers: bool,
    customer_data_size_varies: bool,
    some_customers_inactive: bool,
    compliance_requirements: bool,
    expected_growth: str,  # "low", "medium", "high"
) -> AssessmentResult:
    """
    Assess whether multi-tenancy is appropriate for your use case.

    Returns a recommendation with reasoning.
    """

    score = 0
    reasons = []
    considerations = []

    # Factor 1: Number of customers
    if num_customers >= 100:
        score += 30
        reasons.append(f"High customer count ({num_customers}) benefits from MT efficiency")
    elif num_customers >= 10:
        score += 20
        reasons.append(f"Moderate customer count ({num_customers}) suitable for MT")
    else:
        score -= 10
        considerations.append(f"Low customer count ({num_customers}) - separate collections may be simpler")

    # Factor 2: Data isolation
    if data_isolation_required:
        score += 25
        reasons.append("Data isolation requirement matches MT's core strength")
    else:
        considerations.append("No strict isolation needed - consider simpler approaches")

    # Factor 3: Schema consistency
    if same_schema_all_customers:
        score += 20
        reasons.append("Consistent schema across customers ideal for MT")
    else:
        score -= 20
        considerations.append("Different schemas per customer - MT may not fit")

    # Factor 4: Variable data sizes
    if customer_data_size_varies:
        score += 15
        reasons.append("Variable data sizes benefit from MT's per-tenant sharding")

    # Factor 5: Inactive customers
    if some_customers_inactive:
        score += 15
        reasons.append("Inactive customers can be offloaded to save resources")

    # Factor 6: Compliance
    if compliance_requirements:
        score += 10
        reasons.append("MT provides audit-friendly tenant isolation")

    # Factor 7: Growth expectation
    if expected_growth == "high":
        score += 15
        reasons.append("High growth scenarios benefit from MT scalability")
    elif expected_growth == "medium":
        score += 5

    # Determine recommendation
    if score >= 60:
        recommendation = Recommendation.MULTI_TENANCY
    elif score >= 30:
        if same_schema_all_customers:
            recommendation = Recommendation.MULTI_TENANCY
        else:
            recommendation = Recommendation.SEPARATE_COLLECTIONS
    elif num_customers < 5:
        recommendation = Recommendation.SINGLE_COLLECTION
    else:
        recommendation = Recommendation.SEPARATE_COLLECTIONS

    return AssessmentResult(
        recommendation=recommendation,
        score=score,
        reasons=reasons,
        considerations=considerations
    )


def print_assessment(result: AssessmentResult):
    """Display assessment results."""

    print("\n" + "=" * 60)
    print("MULTI-TENANCY ASSESSMENT RESULTS")
    print("=" * 60)

    print(f"\n📊 Score: {result.score}/100")

    # Recommendation with explanation
    rec_text = {
        Recommendation.MULTI_TENANCY: "✅ MULTI-TENANCY RECOMMENDED",
        Recommendation.SINGLE_COLLECTION: "📦 SINGLE COLLECTION (with filters)",
        Recommendation.SEPARATE_COLLECTIONS: "📂 SEPARATE COLLECTIONS per customer",
        Recommendation.SEPARATE_CLUSTERS: "🏢 SEPARATE CLUSTERS per customer",
    }
    print(f"\n🎯 Recommendation: {rec_text[result.recommendation]}")

    print("\n✓ Reasons for recommendation:")
    for reason in result.reasons:
        print(f"   • {reason}")

    if result.considerations:
        print("\n⚠️  Considerations:")
        for consideration in result.considerations:
            print(f"   • {consideration}")

    # Architecture guidance
    print("\n" + "-" * 60)
    print("ARCHITECTURE GUIDANCE")
    print("-" * 60)

    if result.recommendation == Recommendation.MULTI_TENANCY:
        print("""
Multi-tenancy architecture:
┌─────────────────────────────────────┐
│         Weaviate Cluster            │
│  ┌─────────────────────────────┐    │
│  │   Multi-Tenant Collection   │    │
│  │  ┌───────┐ ┌───────┐       │    │
│  │  │Tenant1│ │Tenant2│ ...   │    │
│  │  └───────┘ └───────┘       │    │
│  └─────────────────────────────┘    │
└─────────────────────────────────────┘

Benefits:
• Single collection schema to manage
• Automatic data isolation
• Cost-effective scaling
• Easy tenant lifecycle management
        """)
    elif result.recommendation == Recommendation.SEPARATE_COLLECTIONS:
        print("""
Separate collections architecture:
┌─────────────────────────────────────┐
│         Weaviate Cluster            │
│  ┌──────────┐  ┌──────────┐        │
│  │Collection│  │Collection│  ...   │
│  │ Customer1│  │ Customer2│        │
│  └──────────┘  └──────────┘        │
└─────────────────────────────────────┘

Benefits:
• Different schemas per customer
• Independent configuration
• Simple queries (no tenant context)

Drawbacks:
• More collections to manage
• Higher overhead per customer
        """)


def run_interactive_assessment():
    """Run an interactive assessment."""

    print("=" * 60)
    print("MULTI-TENANCY ASSESSMENT TOOL")
    print("=" * 60)
    print("\nAnswer these questions to get a recommendation:\n")

    # Collect inputs
    num_customers = int(input("How many customers/tenants will you serve? "))
    isolation = input("Is strict data isolation required? (y/n) ").lower() == 'y'
    same_schema = input("Do all customers have the same data schema? (y/n) ").lower() == 'y'
    variable_size = input("Do customer data sizes vary significantly? (y/n) ").lower() == 'y'
    inactive = input("Will some customers be inactive for long periods? (y/n) ").lower() == 'y'
    compliance = input("Do you have compliance/audit requirements? (y/n) ").lower() == 'y'
    growth = input("Expected growth rate? (low/medium/high) ").lower()

    # Run assessment
    result = assess_multi_tenancy_fit(
        num_customers=num_customers,
        data_isolation_required=isolation,
        same_schema_all_customers=same_schema,
        customer_data_size_varies=variable_size,
        some_customers_inactive=inactive,
        compliance_requirements=compliance,
        expected_growth=growth
    )

    print_assessment(result)


def run_example_scenarios():
    """Run example assessment scenarios."""

    print("=" * 60)
    print("Tutorial 22: Multi-Tenancy Assessment")
    print("=" * 60)

    scenarios = [
        {
            "name": "SaaS Platform (100+ customers)",
            "params": {
                "num_customers": 150,
                "data_isolation_required": True,
                "same_schema_all_customers": True,
                "customer_data_size_varies": True,
                "some_customers_inactive": True,
                "compliance_requirements": True,
                "expected_growth": "high"
            }
        },
        {
            "name": "Small Agency (5 clients)",
            "params": {
                "num_customers": 5,
                "data_isolation_required": True,
                "same_schema_all_customers": False,
                "customer_data_size_varies": False,
                "some_customers_inactive": False,
                "compliance_requirements": False,
                "expected_growth": "low"
            }
        },
        {
            "name": "Enterprise (Single customer, departments)",
            "params": {
                "num_customers": 1,
                "data_isolation_required": False,
                "same_schema_all_customers": True,
                "customer_data_size_varies": False,
                "some_customers_inactive": False,
                "compliance_requirements": False,
                "expected_growth": "medium"
            }
        }
    ]

    for scenario in scenarios:
        print(f"\n\n📋 SCENARIO: {scenario['name']}")
        result = assess_multi_tenancy_fit(**scenario["params"])
        print_assessment(result)


def main():
    import sys

    if len(sys.argv) > 1 and sys.argv[1] == "--interactive":
        run_interactive_assessment()
    else:
        run_example_scenarios()


if __name__ == "__main__":
    main()
