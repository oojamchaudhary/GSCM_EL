"""Seed the database with synthetic data for testing."""
import random
import sys
import os
from datetime import datetime, timezone

os.environ.setdefault("DATABASE_URL", "sqlite:///./supplier_db.sqlite")

from app.core.database import SessionLocal, engine, Base
from app.core.security import hash_password
from app.models.user import User
from app.models.supplier import Supplier, PerformanceRecord
from app.models.procurement import ProcurementRequest, Quotation
from app.models.evaluation import Evaluation, EvaluationCriteria

Base.metadata.create_all(bind=engine)

CATEGORIES = ["Electronics", "Raw Materials", "Logistics", "IT Services", "Manufacturing", "Packaging", "Chemicals"]
COUNTRIES = ["USA", "Germany", "China", "India", "Japan", "UK", "Brazil", "South Korea", "Mexico", "Canada"]
CITIES = {
    "USA": ["New York", "Chicago", "Houston"],
    "Germany": ["Berlin", "Munich", "Frankfurt"],
    "China": ["Shanghai", "Beijing", "Shenzhen"],
    "India": ["Mumbai", "Delhi", "Bangalore"],
    "Japan": ["Tokyo", "Osaka", "Nagoya"],
    "UK": ["London", "Manchester", "Birmingham"],
    "Brazil": ["São Paulo", "Rio de Janeiro"],
    "South Korea": ["Seoul", "Busan"],
    "Mexico": ["Mexico City", "Guadalajara"],
    "Canada": ["Toronto", "Vancouver"],
}

SUPPLIER_NAMES = [
    "TechParts Global", "PrimeSource Materials", "SwiftLogix", "NovaTech Solutions",
    "GreenPack Industries", "Apex Manufacturing", "BlueStar Electronics", "OmniChem Corp",
    "DataBridge IT", "EcoSupply Chain", "Precision Components", "GlobalTrade Hub",
    "SteelWorks International", "DigiCore Systems", "FreshPack Solutions",
    "MaxiTech Industries", "RapidShip Logistics", "ClearView IT", "BioGreen Chemicals",
    "MegaBuild Manufacturing", "SmartParts Inc", "TransGlobal Freight", "NanoTech Labs",
    "PureSource Materials", "EliteLogistics Group",
]


def seed():
    db = SessionLocal()

    if db.query(User).count() > 0:
        print("Database already seeded. Use --force to reseed.")
        if "--force" not in sys.argv:
            db.close()
            return
        for model in [Evaluation, Quotation, ProcurementRequest, PerformanceRecord, Supplier, EvaluationCriteria, User]:
            db.query(model).delete()
        db.commit()

    # Users
    users = [
        User(email="admin@example.com", name="Admin User", hashed_password=hash_password("admin123"), role="admin"),
        User(email="manager@example.com", name="Sarah Johnson", hashed_password=hash_password("manager123"), role="procurement_manager"),
        User(email="analyst@example.com", name="Mike Chen", hashed_password=hash_password("analyst123"), role="analyst"),
        User(email="supplier@example.com", name="David Lee", hashed_password=hash_password("supplier123"), role="supplier"),
    ]
    db.add_all(users)
    db.commit()
    print(f"Created {len(users)} users")

    # Criteria
    criteria = [
        EvaluationCriteria(name="price", description="Competitive pricing", weight=0.20, is_benefit=0),
        EvaluationCriteria(name="quality", description="Product/service quality", weight=0.20, is_benefit=1),
        EvaluationCriteria(name="delivery", description="On-time delivery", weight=0.15, is_benefit=1),
        EvaluationCriteria(name="reliability", description="Supplier reliability", weight=0.15, is_benefit=1),
        EvaluationCriteria(name="experience", description="Industry experience", weight=0.10, is_benefit=1),
        EvaluationCriteria(name="compliance", description="Regulatory compliance", weight=0.10, is_benefit=1),
        EvaluationCriteria(name="sustainability", description="Environmental sustainability", weight=0.10, is_benefit=1),
    ]
    db.add_all(criteria)
    db.commit()

    # Suppliers
    suppliers = []
    for i, name in enumerate(SUPPLIER_NAMES):
        country = random.choice(COUNTRIES)
        city = random.choice(CITIES[country])
        cat = random.choice(CATEGORIES)
        suppliers.append(Supplier(
            name=name,
            contact_person=f"Contact Person {i+1}",
            email=f"contact{i+1}@{name.lower().replace(' ', '')}.com",
            phone=f"+1-555-{random.randint(1000, 9999)}",
            address=f"{random.randint(100, 9999)} Industrial Blvd",
            city=city,
            country=country,
            category=cat,
            description=f"Leading {cat.lower()} supplier with global operations.",
            is_certified=random.random() > 0.3,
            certifications="ISO 9001, ISO 14001" if random.random() > 0.4 else "ISO 9001",
            year_established=random.randint(1985, 2020),
            employee_count=random.randint(50, 5000),
            annual_revenue=round(random.uniform(1_000_000, 500_000_000), 2),
            risk_level=random.choice(["low", "medium", "high"]),
            overall_score=round(random.uniform(3.0, 9.5), 2),
        ))
    db.add_all(suppliers)
    db.commit()
    print(f"Created {len(suppliers)} suppliers")

    # Performance records (quarterly over 2 years)
    periods = [f"{y}-Q{q}" for y in [2023, 2024, 2025] for q in [1, 2, 3, 4]]
    for supplier in suppliers:
        base_quality = random.uniform(5, 9)
        base_delivery = random.uniform(5, 9)
        for period in periods:
            drift = random.uniform(-0.5, 0.5)
            pr = PerformanceRecord(
                supplier_id=supplier.id,
                period=period,
                quality_score=round(min(10, max(1, base_quality + drift + random.gauss(0, 0.5))), 2),
                delivery_score=round(min(10, max(1, base_delivery + drift + random.gauss(0, 0.5))), 2),
                price_score=round(random.uniform(4, 9), 2),
                reliability_score=round(random.uniform(4, 9.5), 2),
                overall_score=round(random.uniform(4, 9), 2),
                orders_completed=random.randint(5, 100),
                defect_rate=round(random.uniform(0.001, 0.12), 4),
                on_time_delivery_rate=round(random.uniform(0.75, 0.99), 4),
            )
            db.add(pr)
    db.commit()
    print(f"Created performance records for all suppliers")

    # Procurement requests
    products = [
        ("Server Rack Components", "Electronics", 500, 150000),
        ("Industrial Steel Sheets", "Raw Materials", 2000, 80000),
        ("Cloud Migration Services", "IT Services", 1, 200000),
        ("Shipping Containers", "Logistics", 50, 75000),
        ("PCB Assemblies", "Electronics", 10000, 300000),
        ("Polymer Granules", "Chemicals", 5000, 45000),
        ("Cardboard Packaging", "Packaging", 20000, 25000),
        ("CNC Machine Parts", "Manufacturing", 200, 120000),
    ]
    manager = db.query(User).filter(User.role == "procurement_manager").first()
    proc_requests = []
    for title, cat, qty, budget in products:
        pr = ProcurementRequest(
            title=title,
            description=f"Procurement request for {title}",
            product_category=cat,
            quantity=qty,
            budget=budget,
            created_by=manager.id,
            status=random.choice(["open", "evaluating", "awarded", "closed"]),
        )
        proc_requests.append(pr)
    db.add_all(proc_requests)
    db.commit()
    print(f"Created {len(proc_requests)} procurement requests")

    # Quotations
    for pr in proc_requests:
        eligible = [s for s in suppliers if s.category == pr.product_category]
        if not eligible:
            eligible = random.sample(suppliers, min(4, len(suppliers)))
        for supplier in random.sample(eligible, min(3, len(eligible))):
            unit_price = round(pr.budget / pr.quantity * random.uniform(0.7, 1.3), 2)
            q = Quotation(
                procurement_request_id=pr.id,
                supplier_id=supplier.id,
                unit_price=unit_price,
                total_price=round(unit_price * pr.quantity, 2),
                delivery_days=random.randint(7, 60),
                warranty_months=random.choice([0, 6, 12, 24]),
                status=random.choice(["submitted", "under_review", "accepted", "rejected"]),
            )
            db.add(q)
    db.commit()
    print("Created quotations")

    # Evaluations
    analyst = db.query(User).filter(User.role == "analyst").first()
    for supplier in suppliers:
        ev = Evaluation(
            supplier_id=supplier.id,
            evaluated_by=analyst.id,
            price_score=round(random.uniform(3, 9.5), 1),
            quality_score=round(random.uniform(3, 9.5), 1),
            delivery_score=round(random.uniform(3, 9.5), 1),
            reliability_score=round(random.uniform(3, 9.5), 1),
            experience_score=round(random.uniform(3, 9.5), 1),
            compliance_score=round(random.uniform(3, 9.5), 1),
            sustainability_score=round(random.uniform(3, 9.5), 1),
            overall_score=supplier.overall_score,
            risk_level=supplier.risk_level,
        )
        db.add(ev)
    db.commit()
    print("Created evaluations")

    db.close()
    print("\nSeed complete! Login credentials:")
    print("  Admin:    admin@example.com / admin123")
    print("  Manager:  manager@example.com / manager123")
    print("  Analyst:  analyst@example.com / analyst123")
    print("  Supplier: supplier@example.com / supplier123")


if __name__ == "__main__":
    seed()
