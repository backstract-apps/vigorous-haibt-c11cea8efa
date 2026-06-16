from sqlalchemy.ext.declarative import as_declarative, declared_attr
from sqlalchemy.orm import class_mapper
import uuid
from datetime import datetime
from decimal import Decimal

from sqlalchemy import Column, Integer, String, Boolean, DateTime, Time, Float, Text, ForeignKey, JSON, Numeric, Date, \
    TIMESTAMP, UUID, LargeBinary, text as text_sql, Interval
from sqlalchemy.types import Enum
from sqlalchemy.ext.declarative import declarative_base


@as_declarative()
class Base:
    id: int
    __name__: str

    # Auto-generate table name if not provided
    @declared_attr
    def __tablename__(cls):
        return cls.__name__.lower()

    # Generic to_dict() method
    def to_dict(self):
        """
        Converts the SQLAlchemy model instance to a dictionary, ensuring UUID fields are converted to strings.
        """
        result = {}
        for column in class_mapper(self.__class__).columns:
            value = getattr(self, column.key)
                # Handle UUID fields
            if isinstance(value, uuid.UUID):
                value = str(value)
            # Handle datetime fields
            elif isinstance(value, datetime):
                value = value.isoformat()  # Convert to ISO 8601 string
            # Handle Decimal fields
            elif isinstance(value, Decimal):
                value = float(value)

            result[column.key] = value
        return result




class Alarms(Base):
    __tablename__ = "alarms"

    id = Column(Integer, primary_key=True, autoincrement=True)
    user_id = Column(Integer)
    alarm_label = Column(String, nullable=True)
    alarm_time = Column(String)
    recurrence_days = Column(String, nullable=True)
    is_active = Column(Integer)
    linked_routine_id = Column(Integer, nullable=True)
    created_at_dt = Column(DateTime, nullable=True, server_default=text_sql("now()"))
    updated_at_dt = Column(DateTime, nullable=True, server_default=text_sql("now()"))


class AutoReplyTemplates(Base):
    __tablename__ = "auto_reply_templates"

    id = Column(Integer, primary_key=True, autoincrement=True)
    user_id = Column(Integer)
    template_name = Column(String)
    trigger_condition = Column(String, nullable=True)
    reply_text = Column(String)
    language = Column(String)
    is_active = Column(Integer)
    created_at_dt = Column(DateTime, nullable=True, server_default=text_sql("now()"))
    updated_at_dt = Column(DateTime, nullable=True, server_default=text_sql("now()"))


class EventWishHistory(Base):
    __tablename__ = "event_wish_history"

    id = Column(Integer, primary_key=True, autoincrement=True)
    event_id = Column(Integer)
    user_id = Column(Integer)
    wish_message = Column(String)
    delivery_channel = Column(String)
    sent_at_dt = Column(DateTime, server_default=text_sql("now()"))
    active_theme_key = Column(String, nullable=True)


class Events(Base):
    __tablename__ = "events"

    id = Column(Integer, primary_key=True, autoincrement=True)
    user_id = Column(Integer)
    event_name = Column(String)
    event_date_dt = Column(DateTime, server_default=text_sql("now()"))
    event_type = Column(String)
    recurrence = Column(String)
    wish_sent_at_dt = Column(DateTime, nullable=True, server_default=text_sql("now()"))
    notes = Column(String, nullable=True)
    created_at_dt = Column(DateTime, nullable=True, server_default=text_sql("now()"))
    updated_at_dt = Column(DateTime, nullable=True, server_default=text_sql("now()"))


class GeneratedImages(Base):
    __tablename__ = "generated_images"

    id = Column(Integer, primary_key=True, autoincrement=True)
    user_id = Column(Integer)
    image_type = Column(String)
    prompt_text = Column(String)
    image_url = Column(String, nullable=True)
    active_theme_key = Column(String, nullable=True)
    created_at_dt = Column(DateTime, nullable=True, server_default=text_sql("now()"))


class HealthLogs(Base):
    __tablename__ = "health_logs"

    id = Column(Integer, primary_key=True, autoincrement=True)
    user_id = Column(Integer)
    log_date_dt = Column(DateTime, server_default=text_sql("now()"))
    sleep_hours = Column(Float, nullable=True)
    heart_rate = Column(Integer, nullable=True)
    blood_pressure_sys = Column(Integer, nullable=True)
    blood_pressure_dia = Column(Integer, nullable=True)
    blood_sugar = Column(Float, nullable=True)
    body_temp = Column(Float, nullable=True)
    respiratory_rate = Column(Integer, nullable=True)
    water_ml = Column(Integer, nullable=True)
    calories_consumed = Column(Integer, nullable=True)
    steps_count = Column(Integer, nullable=True)
    notes = Column(String, nullable=True)
    created_at_dt = Column(DateTime, nullable=True, server_default=text_sql("now()"))


class IslamicContent(Base):
    __tablename__ = "islamic_content"

    id = Column(Integer, primary_key=True, autoincrement=True)
    content_type = Column(String)
    surah_number = Column(Integer, nullable=True)
    ayah_number = Column(Integer, nullable=True)
    arabic_text = Column(String, nullable=True)
    urdu_text = Column(String, nullable=True)
    english_text = Column(String, nullable=True)
    source_book = Column(String, nullable=True)
    is_offline_cached = Column(Integer)
    created_at_dt = Column(DateTime, nullable=True, server_default=text_sql("now()"))


class NotificationLog(Base):
    __tablename__ = "notification_log"

    id = Column(Integer, primary_key=True, autoincrement=True)
    user_id = Column(Integer)
    notification_type = Column(String)
    title = Column(String)
    body = Column(String, nullable=True)
    is_read = Column(Integer)
    sent_at_dt = Column(DateTime, server_default=text_sql("now()"))
    read_at_dt = Column(DateTime, nullable=True, server_default=text_sql("now()"))


class PrayerTimings(Base):
    __tablename__ = "prayer_timings"

    id = Column(Integer, primary_key=True, autoincrement=True)
    user_id = Column(Integer)
    prayer_date = Column(String)
    location_coords = Column(String)
    calculation_method = Column(String)
    fajr_time = Column(String, nullable=True)
    sunrise_time = Column(String, nullable=True)
    dhuhr_time = Column(String, nullable=True)
    asr_time = Column(String, nullable=True)
    maghrib_time = Column(String, nullable=True)
    isha_time = Column(String, nullable=True)
    qibla_direction = Column(Float, nullable=True)
    created_at_dt = Column(DateTime, nullable=True, server_default=text_sql("now()"))


class Profiles(Base):
    __tablename__ = "profiles"

    id = Column(Integer, primary_key=True, autoincrement=True)
    user_id = Column(Integer)
    name = Column(String)
    preferred_language = Column(String)
    active_theme = Column(String)
    emotional_mode = Column(String, nullable=True)
    location_coords = Column(String, nullable=True)
    created_at_dt = Column(DateTime, nullable=True, server_default=text_sql("now()"))
    updated_at_dt = Column(DateTime, nullable=True, server_default=text_sql("now()"))


class RoutineSteps(Base):
    __tablename__ = "routine_steps"

    id = Column(Integer, primary_key=True, autoincrement=True)
    routine_id = Column(Integer)
    step_order = Column(Integer)
    step_title = Column(String)
    step_description = Column(String, nullable=True)
    duration_minutes = Column(Integer, nullable=True)
    created_at_dt = Column(DateTime, nullable=True, server_default=text_sql("now()"))


class Routines(Base):
    __tablename__ = "routines"

    id = Column(Integer, primary_key=True, autoincrement=True)
    user_id = Column(Integer)
    routine_name = Column(String)
    routine_type = Column(String)
    is_active = Column(Integer)
    created_at_dt = Column(DateTime, nullable=True, server_default=text_sql("now()"))
    updated_at_dt = Column(DateTime, nullable=True, server_default=text_sql("now()"))


class UiThemes(Base):
    __tablename__ = "ui_themes"

    id = Column(Integer, primary_key=True, autoincrement=True)
    theme_key = Column(String)
    theme_name = Column(String)
    primary_color = Column(String)
    accent_color = Column(String, nullable=True)
    background_color = Column(String, nullable=True)
    surface_color = Column(String, nullable=True)
    emotional_mode = Column(String, nullable=True)
    maya_tone_descriptor = Column(String, nullable=True)
    is_custom = Column(Integer)
    created_at_dt = Column(DateTime, nullable=True, server_default=text_sql("now()"))


class Users(Base):
    __tablename__ = "users"

    id = Column(Integer, primary_key=True, autoincrement=True)
    email = Column(String)
    password = Column(String)
    created_at_dt = Column(DateTime, nullable=True, server_default=text_sql("now()"))


class VoiceSessions(Base):
    __tablename__ = "voice_sessions"

    id = Column(Integer, primary_key=True, autoincrement=True)
    user_id = Column(Integer)
    session_start_dt = Column(DateTime, server_default=text_sql("now()"))
    session_end_dt = Column(DateTime, nullable=True, server_default=text_sql("now()"))
    detected_mood = Column(String, nullable=True)
    language_used = Column(String)
    active_theme_key = Column(String, nullable=True)
    transcript = Column(String, nullable=True)
    created_at_dt = Column(DateTime, nullable=True, server_default=text_sql("now()"))


