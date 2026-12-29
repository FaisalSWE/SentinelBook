import random
from datetime import datetime, timedelta
from app.database import SessionLocal
from app.models.db_models import Booking, Resource, User

def seed():
    db = SessionLocal()
    try:
        # Ensure we have at least 50 users
        existing_users = db.query(User).count()
        if existing_users < 50:
            users = [
                User(
                    full_name=f"Test User {i}",
                    email=f"user{i}@sentinelbook.local",
                    password_hash="hashed_password_placeholder",
                )
                for i in range(existing_users + 1, 51)
            ]
            db.bulk_save_objects(users) 
            db.commit()

        # Ensure we have at least 20 resources
        existing_resources = db.query(Resource).count()
        if existing_resources < 20:
            resources = [
                Resource(
                    name=f"Room {i}",
                    category="Meeting Room" if i % 2 == 0 else "Lab",
                    capacity=random.randint(2, 20),
                )
                for i in range(existing_resources + 1, 21)
            ]
            db.bulk_save_objects(resources)
            db.commit()

        # Insert 10,000 historical bookings
        existing_bookings = db.query(Booking).count()
        target = 10000
        if existing_bookings < target:
            base_date = datetime(2025, 1, 1, 8, 0, 0)
            batch = []
            for i in range(target - existing_bookings):
                start = base_date + timedelta(hours=random.randint(0, 8000))
                end = start + timedelta(hours=random.randint(1, 3))
                batch.append(
                    Booking(
                        user_id=random.randint(1, 50),
                        resource_id=random.randint(1, 20),
                        start_time=start,
                        end_time=end,
                        status=random.choice(["confirmed", "confirmed", "cancelled"]),
                    )
                )
                if len(batch) == 1000:
                    db.bulk_save_objects(batch)
                    db.commit()
                    batch.clear()
            if batch:
                db.bulk_save_objects(batch)
                db.commit()

        print(f"Done! Users: {db.query(User).count()}, Resources: {db.query(Resource).count()}, Bookings: {db.query(Booking).count()}")
    finally:
        db.close()

if __name__ == "__main__":
    seed()