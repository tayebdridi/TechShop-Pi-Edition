
from backend.app.database import SessionLocal
from backend.app.models import PlatformSetting

DEFAULT_SETTINGS = {
    "commission_rate": "0.05",
    "payment_expiration_minutes": "15",
}

def seed_platform_settings():
    db = SessionLocal()

    try:
        for key, value in DEFAULT_SETTINGS.items():
            setting = (
                db.query(PlatformSetting)
                .filter_by(setting_key=key)
                .first()
            )

            if setting is None:
                db.add(
                    PlatformSetting(
                        setting_key=key,
                        setting_value=value,
                    )
                )

        db.commit()
        print("Platform settings initialized successfully.")

    except Exception:
        db.rollback()
        raise

    finally:
        db.close()


if __name__ == "__main__":
    seed_platform_settings()
