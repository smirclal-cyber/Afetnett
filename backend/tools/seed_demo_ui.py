"""Yalnızca YENİ ve izole bir SQLite demo veritabanına örnek veri ekler.

Güvenlik kuralları:
- Varsayılan gerçek veritabanı (afetnet_mert_v2.db) üzerinde çalışmaz.
- Var olan bir dosyanın üzerine yazmaz.
- Kaynak kodda sabit parola tutulmaz; DEMO_PASSWORD ortam değişkeni verilmezse
  rastgele güçlü bir parola üretilir ve yalnızca çalıştırma çıktısında gösterilir.
"""

import argparse
import os
import secrets
from datetime import date
from pathlib import Path

from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker

from app.api.geo import Place
from app.db import Base, Disaster, Report, User, initialize
from app.inventory import balance, change, ensure
from app.operations import Aid, History, Member, Priority, Product, Task, Team, Warehouse
from app.scoring import Factors, level, score
from app.security import hash_password


def seed_demo(db_path: Path, password: str) -> dict:
    resolved = db_path.resolve()
    if resolved.name.lower() == "afetnet_mert_v2.db":
        raise SystemExit("Güvenlik: afetnet_mert_v2.db demo verisiyle doldurulamaz.")
    if resolved.exists():
        raise SystemExit(f"Güvenlik: Hedef dosya zaten mevcut ({resolved}). Yeni bir yol seçin.")
    if len(password) < 12:
        raise SystemExit("DEMO_PASSWORD en az 12 karakter olmalıdır.")

    resolved.parent.mkdir(parents=True, exist_ok=True)
    engine = create_engine(
        f"sqlite:///{resolved.as_posix()}",
        connect_args={"check_same_thread": False},
    )
    initialize(engine)
    Session = sessionmaker(bind=engine, expire_on_commit=False)

    pw_hash = hash_password(password)
    with Session() as db:
        admin = User(email="admin@example.com", name="Ayşe Kaya (Admin)", password_hash=pw_hash, role="admin")
        manager = User(email="yonetici@example.com", name="Mehmet Demir (Yönetici)", password_hash=pw_hash, role="yonetici")
        operator = User(email="operator@example.com", name="Zeynep Aydın (Operatör)", password_hash=pw_hash, role="operator")
        member1 = User(email="uye1@example.com", name="Ali Yılmaz (Ekip Üyesi)", password_hash=pw_hash, role="ekip_uyesi")
        member2 = User(email="uye2@example.com", name="Elif Şahin (Ekip Üyesi)", password_hash=pw_hash, role="ekip_uyesi")
        db.add_all([admin, manager, operator, member1, member2])
        db.flush()

        d1 = Disaster(title="Bolu Merkez Sel Felaketi", description="Aşırı yağış sonrası dere taşkını ve yol kapanmaları.", location="Bolu")
        d2 = Disaster(title="Van Erciş Depremi", description="Hasarlı binalar ve geçici barınma ihtiyacı.", location="Van")
        d3 = Disaster(title="İzmir Çeşme Orman Yangını", description="Yerleşim yakınında duman ve tahliye ihtiyacı.", location="İzmir")
        db.add_all([d1, d2, d3])
        db.flush()

        # Harita konumları
        db.add_all([
            Place(disaster_id=d1.id, lat=40.7350, lon=31.6061, category="Sel", day=date(2026, 12, 18)),
            Place(disaster_id=d2.id, lat=39.0287, lon=43.3596, category="Deprem", day=date(2026, 12, 19)),
            Place(disaster_id=d3.id, lat=38.3236, lon=26.3029, category="Yangın", day=date(2026, 12, 20)),
        ])

        # AFETT-39 öncelik değerlendirmeleri
        for dis, f in [
            (d1, Factors(affected=12000, injured=150, urgency=4, infrastructure=3, spread=3)),
            (d2, Factors(affected=95000, injured=4500, urgency=5, infrastructure=5, spread=4)),
            (d3, Factors(affected=4000, injured=20, urgency=3, infrastructure=2, spread=2)),
        ]:
            pts = score(f)
            db.add(Priority(disaster_id=dis.id, author_id=operator.id, factors=f.model_dump_json(), score=pts, level=level(pts)))

        # İhbarlar
        r1 = Report(description="Köprü altı su baskını, araç geçişi kapalı.", location="Bolu", status="inceleniyor", disaster_id=d1.id, user_id=member1.id)
        r2 = Report(description="Okul bahçesinde çadır ihtiyacı.", location="Van", status="bekliyor", disaster_id=d2.id, user_id=member2.id)
        r3 = Report(description="Mahalle girişinde elektrik kesintisi.", location="İzmir", status="bekliyor", disaster_id=None, user_id=member1.id)
        db.add_all([r1, r2, r3])
        db.flush()
        db.add(Place(report_id=r1.id, lat=40.7420, lon=31.6150, category="Sel", day=date(2026, 12, 18)))

        # Ekipler ve görevler
        t1 = Team(name="Karadeniz Arama Kurtarma", specialty="Su Kurtarma", disaster_id=d1.id)
        t2 = Team(name="Doğu Sağlık Ekibi", specialty="Acil Sağlık", disaster_id=d2.id)
        t3 = Team(name="Ege Lojistik Destek", specialty="Lojistik", disaster_id=None)
        db.add_all([t1, t2, t3])
        db.flush()
        db.add_all([Member(team_id=t1.id, user_id=member1.id), Member(team_id=t2.id, user_id=member2.id)])

        task1 = Task(title="Tahliye hattı kontrolü", disaster_id=d1.id, team_id=t1.id, assignee_id=member1.id, status="atandi")
        task2 = Task(title="Sahra çadırı kurulumu", disaster_id=d2.id, team_id=t2.id, assignee_id=member2.id, status="atandi")
        db.add_all([task1, task2])
        db.flush()
        db.add_all([
            History(task_id=task1.id, actor_id=operator.id, status="atandi"),
            History(task_id=task2.id, actor_id=operator.id, status="atandi"),
        ])

        # Depo, ürün, stok ve kritik stok uyarısı
        wh = ensure(db, Warehouse, name="Ankara Merkez Depo")
        p_water = ensure(db, Product, name="İçme Suyu", unit="litre")
        p_tent = ensure(db, Product, name="Aile Çadırı", unit="adet")
        p_blanket = ensure(db, Product, name="Battaniye", unit="adet")

        s_water = balance(db, wh.id, p_water.id, True)
        s_water.threshold = 50
        change(db, s_water, 120, "giris", admin.id, "DEMO-WATER-IN-1")

        s_tent = balance(db, wh.id, p_tent.id, True)
        s_tent.threshold = 20
        change(db, s_tent, 12, "giris", admin.id, "DEMO-TENT-IN-1")  # Kritik stok (12 <= 20)

        s_blanket = balance(db, wh.id, p_blanket.id, True)
        s_blanket.threshold = 30
        change(db, s_blanket, 25, "giris", admin.id, "DEMO-BLANKET-IN-1")  # Kritik stok (25 <= 30)

        # Yardım talepleri
        db.add_all([
            Aid(disaster_id=d1.id, user_id=member1.id, product_id=p_water.id, item="İçme Suyu", unit="litre", quantity=20, priority="kritik", status="bekliyor"),
            Aid(disaster_id=d2.id, user_id=member2.id, product_id=p_tent.id, item="Aile Çadırı", unit="adet", quantity=5, priority="yuksek", status="onaylandi"),
        ])
        db.commit()

    engine.dispose()
    return {
        "db_path": str(resolved),
        "users": [
            "admin@example.com",
            "yonetici@example.com",
            "operator@example.com",
            "uye1@example.com",
            "uye2@example.com",
        ],
    }


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--db", required=True, help="Oluşturulacak yeni SQLite dosya yolu")
    args = parser.parse_args()
    password = os.getenv("DEMO_PASSWORD") or secrets.token_urlsafe(12)
    info = seed_demo(Path(args.db), password)
    print(f"Demo veritabanı oluşturuldu: {info['db_path']}")
    print("Örnek hesaplar:")
    for email in info["users"]:
        print(f"  - {email}")
    if not os.getenv("DEMO_PASSWORD"):
        print(f"Oluşturulan tek seferlik parola: {password}")


if __name__ == "__main__":
    main()
