from pydantic import BaseModel,Field,field_validator

import datetime

import uuid

from typing import Any, Dict, List,Optional,Tuple,Union

import re

class Alarms(BaseModel):
    user_id: int
    alarm_label: Optional[str]=None
    alarm_time: str
    recurrence_days: Optional[str]=None
    is_active: int
    linked_routine_id: Optional[Union[int, float]]=None
    created_at_dt: Optional[Any]=None
    updated_at_dt: Optional[Any]=None


class ReadAlarms(BaseModel):
    user_id: int
    alarm_label: Optional[str]=None
    alarm_time: str
    recurrence_days: Optional[str]=None
    is_active: int
    linked_routine_id: Optional[Union[int, float]]=None
    created_at_dt: Optional[Any]=None
    updated_at_dt: Optional[Any]=None
    class Config:
        from_attributes = True


class AutoReplyTemplates(BaseModel):
    user_id: int
    template_name: str
    trigger_condition: Optional[str]=None
    reply_text: str
    language: str
    is_active: int
    created_at_dt: Optional[Any]=None
    updated_at_dt: Optional[Any]=None


class ReadAutoReplyTemplates(BaseModel):
    user_id: int
    template_name: str
    trigger_condition: Optional[str]=None
    reply_text: str
    language: str
    is_active: int
    created_at_dt: Optional[Any]=None
    updated_at_dt: Optional[Any]=None
    class Config:
        from_attributes = True


class EventWishHistory(BaseModel):
    event_id: int
    user_id: int
    wish_message: str
    delivery_channel: str
    sent_at_dt: Any
    active_theme_key: Optional[str]=None


class ReadEventWishHistory(BaseModel):
    event_id: int
    user_id: int
    wish_message: str
    delivery_channel: str
    sent_at_dt: Any
    active_theme_key: Optional[str]=None
    class Config:
        from_attributes = True


class Events(BaseModel):
    user_id: int
    event_name: str
    event_date_dt: Any
    event_type: str
    recurrence: str
    wish_sent_at_dt: Optional[Any]=None
    notes: Optional[str]=None
    created_at_dt: Optional[Any]=None
    updated_at_dt: Optional[Any]=None


class ReadEvents(BaseModel):
    user_id: int
    event_name: str
    event_date_dt: Any
    event_type: str
    recurrence: str
    wish_sent_at_dt: Optional[Any]=None
    notes: Optional[str]=None
    created_at_dt: Optional[Any]=None
    updated_at_dt: Optional[Any]=None
    class Config:
        from_attributes = True


class GeneratedImages(BaseModel):
    user_id: int
    image_type: str
    prompt_text: str
    image_url: Optional[str]=None
    active_theme_key: Optional[str]=None
    created_at_dt: Optional[Any]=None


class ReadGeneratedImages(BaseModel):
    user_id: int
    image_type: str
    prompt_text: str
    image_url: Optional[str]=None
    active_theme_key: Optional[str]=None
    created_at_dt: Optional[Any]=None
    class Config:
        from_attributes = True


class HealthLogs(BaseModel):
    user_id: int
    log_date_dt: Any
    sleep_hours: Optional[float]=None
    heart_rate: Optional[Union[int, float]]=None
    blood_pressure_sys: Optional[Union[int, float]]=None
    blood_pressure_dia: Optional[Union[int, float]]=None
    blood_sugar: Optional[float]=None
    body_temp: Optional[float]=None
    respiratory_rate: Optional[Union[int, float]]=None
    water_ml: Optional[Union[int, float]]=None
    calories_consumed: Optional[Union[int, float]]=None
    steps_count: Optional[Union[int, float]]=None
    notes: Optional[str]=None
    created_at_dt: Optional[Any]=None


class ReadHealthLogs(BaseModel):
    user_id: int
    log_date_dt: Any
    sleep_hours: Optional[float]=None
    heart_rate: Optional[Union[int, float]]=None
    blood_pressure_sys: Optional[Union[int, float]]=None
    blood_pressure_dia: Optional[Union[int, float]]=None
    blood_sugar: Optional[float]=None
    body_temp: Optional[float]=None
    respiratory_rate: Optional[Union[int, float]]=None
    water_ml: Optional[Union[int, float]]=None
    calories_consumed: Optional[Union[int, float]]=None
    steps_count: Optional[Union[int, float]]=None
    notes: Optional[str]=None
    created_at_dt: Optional[Any]=None
    class Config:
        from_attributes = True


class IslamicContent(BaseModel):
    content_type: str
    surah_number: Optional[Union[int, float]]=None
    ayah_number: Optional[Union[int, float]]=None
    arabic_text: Optional[str]=None
    urdu_text: Optional[str]=None
    english_text: Optional[str]=None
    source_book: Optional[str]=None
    is_offline_cached: int
    created_at_dt: Optional[Any]=None


class ReadIslamicContent(BaseModel):
    content_type: str
    surah_number: Optional[Union[int, float]]=None
    ayah_number: Optional[Union[int, float]]=None
    arabic_text: Optional[str]=None
    urdu_text: Optional[str]=None
    english_text: Optional[str]=None
    source_book: Optional[str]=None
    is_offline_cached: int
    created_at_dt: Optional[Any]=None
    class Config:
        from_attributes = True


class NotificationLog(BaseModel):
    user_id: int
    notification_type: str
    title: str
    body: Optional[str]=None
    is_read: int
    sent_at_dt: Any
    read_at_dt: Optional[Any]=None


class ReadNotificationLog(BaseModel):
    user_id: int
    notification_type: str
    title: str
    body: Optional[str]=None
    is_read: int
    sent_at_dt: Any
    read_at_dt: Optional[Any]=None
    class Config:
        from_attributes = True


class PrayerTimings(BaseModel):
    user_id: int
    prayer_date: str
    location_coords: str
    calculation_method: str
    fajr_time: Optional[str]=None
    sunrise_time: Optional[str]=None
    dhuhr_time: Optional[str]=None
    asr_time: Optional[str]=None
    maghrib_time: Optional[str]=None
    isha_time: Optional[str]=None
    qibla_direction: Optional[float]=None
    created_at_dt: Optional[Any]=None


class ReadPrayerTimings(BaseModel):
    user_id: int
    prayer_date: str
    location_coords: str
    calculation_method: str
    fajr_time: Optional[str]=None
    sunrise_time: Optional[str]=None
    dhuhr_time: Optional[str]=None
    asr_time: Optional[str]=None
    maghrib_time: Optional[str]=None
    isha_time: Optional[str]=None
    qibla_direction: Optional[float]=None
    created_at_dt: Optional[Any]=None
    class Config:
        from_attributes = True


class Profiles(BaseModel):
    user_id: int
    name: str
    preferred_language: str
    active_theme: str
    emotional_mode: Optional[str]=None
    location_coords: Optional[str]=None
    created_at_dt: Optional[Any]=None
    updated_at_dt: Optional[Any]=None


class ReadProfiles(BaseModel):
    user_id: int
    name: str
    preferred_language: str
    active_theme: str
    emotional_mode: Optional[str]=None
    location_coords: Optional[str]=None
    created_at_dt: Optional[Any]=None
    updated_at_dt: Optional[Any]=None
    class Config:
        from_attributes = True


class RoutineSteps(BaseModel):
    routine_id: int
    step_order: int
    step_title: str
    step_description: Optional[str]=None
    duration_minutes: Optional[Union[int, float]]=None
    created_at_dt: Optional[Any]=None


class ReadRoutineSteps(BaseModel):
    routine_id: int
    step_order: int
    step_title: str
    step_description: Optional[str]=None
    duration_minutes: Optional[Union[int, float]]=None
    created_at_dt: Optional[Any]=None
    class Config:
        from_attributes = True


class Routines(BaseModel):
    user_id: int
    routine_name: str
    routine_type: str
    is_active: int
    created_at_dt: Optional[Any]=None
    updated_at_dt: Optional[Any]=None


class ReadRoutines(BaseModel):
    user_id: int
    routine_name: str
    routine_type: str
    is_active: int
    created_at_dt: Optional[Any]=None
    updated_at_dt: Optional[Any]=None
    class Config:
        from_attributes = True


class UiThemes(BaseModel):
    theme_key: str
    theme_name: str
    primary_color: str
    accent_color: Optional[str]=None
    background_color: Optional[str]=None
    surface_color: Optional[str]=None
    emotional_mode: Optional[str]=None
    maya_tone_descriptor: Optional[str]=None
    is_custom: int
    created_at_dt: Optional[Any]=None


class ReadUiThemes(BaseModel):
    theme_key: str
    theme_name: str
    primary_color: str
    accent_color: Optional[str]=None
    background_color: Optional[str]=None
    surface_color: Optional[str]=None
    emotional_mode: Optional[str]=None
    maya_tone_descriptor: Optional[str]=None
    is_custom: int
    created_at_dt: Optional[Any]=None
    class Config:
        from_attributes = True


class Users(BaseModel):
    email: str
    password: str
    created_at_dt: Optional[Any]=None


class ReadUsers(BaseModel):
    email: str
    password: str
    created_at_dt: Optional[Any]=None
    class Config:
        from_attributes = True


class VoiceSessions(BaseModel):
    user_id: int
    session_start_dt: Any
    session_end_dt: Optional[Any]=None
    detected_mood: Optional[str]=None
    language_used: str
    active_theme_key: Optional[str]=None
    transcript: Optional[str]=None
    created_at_dt: Optional[Any]=None


class ReadVoiceSessions(BaseModel):
    user_id: int
    session_start_dt: Any
    session_end_dt: Optional[Any]=None
    detected_mood: Optional[str]=None
    language_used: str
    active_theme_key: Optional[str]=None
    transcript: Optional[str]=None
    created_at_dt: Optional[Any]=None
    class Config:
        from_attributes = True




class PostAlarms(BaseModel):
    user_id: Union[int, float] = Field(...)
    alarm_label: Optional[str]=None
    alarm_time: str = Field(..., max_length=10)
    recurrence_days: Optional[str]=None
    is_active: Union[int, float] = Field(...)
    linked_routine_id: Optional[Union[int, float]]=None
    created_at_dt: Optional[str]=None
    updated_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PutAlarmsId(BaseModel):
    id: str = Field(..., max_length=100)
    user_id: Union[int, float] = Field(...)
    alarm_label: Optional[str]=None
    alarm_time: str = Field(..., max_length=10)
    recurrence_days: Optional[str]=None
    is_active: Union[int, float] = Field(...)
    linked_routine_id: Optional[Union[int, float]]=None
    created_at_dt: Optional[str]=None
    updated_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PostEvents(BaseModel):
    user_id: Union[int, float] = Field(...)
    event_name: str = Field(..., max_length=150)
    event_date_dt: str = Field(..., max_length=100)
    event_type: str = Field(..., max_length=50)
    recurrence: str = Field(..., max_length=20)
    wish_sent_at_dt: Optional[str]=None
    notes: Optional[str]=None
    created_at_dt: Optional[str]=None
    updated_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PutEventsId(BaseModel):
    id: str = Field(..., max_length=100)
    user_id: Union[int, float] = Field(...)
    event_name: str = Field(..., max_length=150)
    event_date_dt: str = Field(..., max_length=100)
    event_type: str = Field(..., max_length=50)
    recurrence: str = Field(..., max_length=20)
    wish_sent_at_dt: Optional[str]=None
    notes: Optional[str]=None
    created_at_dt: Optional[str]=None
    updated_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PostAutoReplyTemplates(BaseModel):
    user_id: Union[int, float] = Field(...)
    template_name: str = Field(..., max_length=100)
    trigger_condition: Optional[str]=None
    reply_text: str = Field(..., max_length=100)
    language: str = Field(..., max_length=10)
    is_active: Union[int, float] = Field(...)
    created_at_dt: Optional[str]=None
    updated_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PutAutoReplyTemplatesId(BaseModel):
    id: str = Field(..., max_length=100)
    user_id: Union[int, float] = Field(...)
    template_name: str = Field(..., max_length=100)
    trigger_condition: Optional[str]=None
    reply_text: str = Field(..., max_length=100)
    language: str = Field(..., max_length=10)
    is_active: Union[int, float] = Field(...)
    created_at_dt: Optional[str]=None
    updated_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PostEventWishHistory(BaseModel):
    event_id: Union[int, float] = Field(...)
    user_id: Union[int, float] = Field(...)
    wish_message: str = Field(..., max_length=100)
    delivery_channel: str = Field(..., max_length=50)
    sent_at_dt: str = Field(..., max_length=100)
    active_theme_key: Optional[str]=None

    class Config:
        from_attributes = True



class PutEventWishHistoryId(BaseModel):
    id: str = Field(..., max_length=100)
    event_id: Union[int, float] = Field(...)
    user_id: Union[int, float] = Field(...)
    wish_message: str = Field(..., max_length=100)
    delivery_channel: str = Field(..., max_length=50)
    sent_at_dt: str = Field(..., max_length=100)
    active_theme_key: Optional[str]=None

    class Config:
        from_attributes = True



class PostNotificationLog(BaseModel):
    user_id: Union[int, float] = Field(...)
    notification_type: str = Field(..., max_length=80)
    title: str = Field(..., max_length=255)
    body: Optional[str]=None
    is_read: Union[int, float] = Field(...)
    sent_at_dt: str = Field(..., max_length=100)
    read_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PostVoiceSessions(BaseModel):
    user_id: Union[int, float] = Field(...)
    session_start_dt: str = Field(..., max_length=100)
    session_end_dt: Optional[str]=None
    detected_mood: Optional[str]=None
    language_used: str = Field(..., max_length=10)
    active_theme_key: Optional[str]=None
    transcript: Optional[str]=None
    created_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PutVoiceSessionsId(BaseModel):
    id: str = Field(..., max_length=100)
    user_id: Union[int, float] = Field(...)
    session_start_dt: str = Field(..., max_length=100)
    session_end_dt: Optional[str]=None
    detected_mood: Optional[str]=None
    language_used: str = Field(..., max_length=10)
    active_theme_key: Optional[str]=None
    transcript: Optional[str]=None
    created_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PostUiThemes(BaseModel):
    theme_key: str = Field(..., max_length=50)
    theme_name: str = Field(..., max_length=100)
    primary_color: str = Field(..., max_length=20)
    accent_color: Optional[str]=None
    background_color: Optional[str]=None
    surface_color: Optional[str]=None
    emotional_mode: Optional[str]=None
    maya_tone_descriptor: Optional[str]=None
    is_custom: Union[int, float] = Field(...)
    created_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PutUiThemesId(BaseModel):
    id: str = Field(..., max_length=100)
    theme_key: str = Field(..., max_length=50)
    theme_name: str = Field(..., max_length=100)
    primary_color: str = Field(..., max_length=20)
    accent_color: Optional[str]=None
    background_color: Optional[str]=None
    surface_color: Optional[str]=None
    emotional_mode: Optional[str]=None
    maya_tone_descriptor: Optional[str]=None
    is_custom: Union[int, float] = Field(...)
    created_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PutNotificationLogId(BaseModel):
    id: str = Field(..., max_length=100)
    user_id: Union[int, float] = Field(...)
    notification_type: str = Field(..., max_length=80)
    title: str = Field(..., max_length=255)
    body: Optional[str]=None
    is_read: Union[int, float] = Field(...)
    sent_at_dt: str = Field(..., max_length=100)
    read_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PostUsers(BaseModel):
    email: str = Field(..., max_length=255)
    password: str = Field(..., max_length=255)
    created_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PostRoutines(BaseModel):
    user_id: Union[int, float] = Field(...)
    routine_name: str = Field(..., max_length=150)
    routine_type: str = Field(..., max_length=30)
    is_active: Union[int, float] = Field(...)
    created_at_dt: Optional[str]=None
    updated_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PutRoutinesId(BaseModel):
    id: str = Field(..., max_length=100)
    user_id: Union[int, float] = Field(...)
    routine_name: str = Field(..., max_length=150)
    routine_type: str = Field(..., max_length=30)
    is_active: Union[int, float] = Field(...)
    created_at_dt: Optional[str]=None
    updated_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PostIslamicContent(BaseModel):
    content_type: str = Field(..., max_length=50)
    surah_number: Optional[Union[int, float]]=None
    ayah_number: Optional[Union[int, float]]=None
    arabic_text: Optional[str]=None
    urdu_text: Optional[str]=None
    english_text: Optional[str]=None
    source_book: Optional[str]=None
    is_offline_cached: Union[int, float] = Field(...)
    created_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PutIslamicContentId(BaseModel):
    id: str = Field(..., max_length=100)
    content_type: str = Field(..., max_length=50)
    surah_number: Optional[Union[int, float]]=None
    ayah_number: Optional[Union[int, float]]=None
    arabic_text: Optional[str]=None
    urdu_text: Optional[str]=None
    english_text: Optional[str]=None
    source_book: Optional[str]=None
    is_offline_cached: Union[int, float] = Field(...)
    created_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PostGeneratedImages(BaseModel):
    user_id: Union[int, float] = Field(...)
    image_type: str = Field(..., max_length=50)
    prompt_text: str = Field(..., max_length=100)
    image_url: Optional[str]=None
    active_theme_key: Optional[str]=None
    created_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PutGeneratedImagesId(BaseModel):
    id: str = Field(..., max_length=100)
    user_id: Union[int, float] = Field(...)
    image_type: str = Field(..., max_length=50)
    prompt_text: str = Field(..., max_length=100)
    image_url: Optional[str]=None
    active_theme_key: Optional[str]=None
    created_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PostProfiles(BaseModel):
    user_id: Union[int, float] = Field(...)
    name: str = Field(..., max_length=100)
    preferred_language: str = Field(..., max_length=10)
    active_theme: str = Field(..., max_length=50)
    emotional_mode: Optional[str]=None
    location_coords: Optional[str]=None
    created_at_dt: Optional[str]=None
    updated_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PutProfilesId(BaseModel):
    id: str = Field(..., max_length=100)
    user_id: Union[int, float] = Field(...)
    name: str = Field(..., max_length=100)
    preferred_language: str = Field(..., max_length=10)
    active_theme: str = Field(..., max_length=50)
    emotional_mode: Optional[str]=None
    location_coords: Optional[str]=None
    created_at_dt: Optional[str]=None
    updated_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PostPlatformAuthPackageMaysonAuthUserLogin(BaseModel):
    email: str = Field(..., max_length=100)
    password: str = Field(..., max_length=100)

    class Config:
        from_attributes = True



class PostHealthLogs(BaseModel):
    user_id: Union[int, float] = Field(...)
    log_date_dt: str = Field(..., max_length=100)
    sleep_hours: Optional[Any]=None
    heart_rate: Optional[Union[int, float]]=None
    blood_pressure_sys: Optional[Union[int, float]]=None
    blood_pressure_dia: Optional[Union[int, float]]=None
    blood_sugar: Optional[Any]=None
    body_temp: Optional[Any]=None
    respiratory_rate: Optional[Union[int, float]]=None
    water_ml: Optional[Union[int, float]]=None
    calories_consumed: Optional[Union[int, float]]=None
    steps_count: Optional[Union[int, float]]=None
    notes: Optional[str]=None
    created_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PostRoutineSteps(BaseModel):
    routine_id: Union[int, float] = Field(...)
    step_order: Union[int, float] = Field(...)
    step_title: str = Field(..., max_length=150)
    step_description: Optional[str]=None
    duration_minutes: Optional[Union[int, float]]=None
    created_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PutRoutineStepsId(BaseModel):
    id: str = Field(..., max_length=100)
    routine_id: Union[int, float] = Field(...)
    step_order: Union[int, float] = Field(...)
    step_title: str = Field(..., max_length=150)
    step_description: Optional[str]=None
    duration_minutes: Optional[Union[int, float]]=None
    created_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PostPrayerTimings(BaseModel):
    user_id: Union[int, float] = Field(...)
    prayer_date: str = Field(..., max_length=100)
    location_coords: str = Field(..., max_length=100)
    calculation_method: str = Field(..., max_length=50)
    fajr_time: Optional[str]=None
    sunrise_time: Optional[str]=None
    dhuhr_time: Optional[str]=None
    asr_time: Optional[str]=None
    maghrib_time: Optional[str]=None
    isha_time: Optional[str]=None
    qibla_direction: Optional[Any]=None
    created_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PutUsersId(BaseModel):
    id: str = Field(..., max_length=100)
    email: str = Field(..., max_length=255)
    password: str = Field(..., max_length=255)
    created_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PutPrayerTimingsId(BaseModel):
    id: str = Field(..., max_length=100)
    user_id: Union[int, float] = Field(...)
    prayer_date: str = Field(..., max_length=100)
    location_coords: str = Field(..., max_length=100)
    calculation_method: str = Field(..., max_length=50)
    fajr_time: Optional[str]=None
    sunrise_time: Optional[str]=None
    dhuhr_time: Optional[str]=None
    asr_time: Optional[str]=None
    maghrib_time: Optional[str]=None
    isha_time: Optional[str]=None
    qibla_direction: Optional[Any]=None
    created_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PutHealthLogsId(BaseModel):
    id: str = Field(..., max_length=100)
    user_id: Union[int, float] = Field(...)
    log_date_dt: str = Field(..., max_length=100)
    sleep_hours: Optional[Any]=None
    heart_rate: Optional[Union[int, float]]=None
    blood_pressure_sys: Optional[Union[int, float]]=None
    blood_pressure_dia: Optional[Union[int, float]]=None
    blood_sugar: Optional[Any]=None
    body_temp: Optional[Any]=None
    respiratory_rate: Optional[Union[int, float]]=None
    water_ml: Optional[Union[int, float]]=None
    calories_consumed: Optional[Union[int, float]]=None
    steps_count: Optional[Union[int, float]]=None
    notes: Optional[str]=None
    created_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PostPlatformAuthPackageMaysonAuthUserRegister(BaseModel):
    email: str = Field(..., max_length=100)
    password: str = Field(..., max_length=100)

    class Config:
        from_attributes = True



# Query Parameter Validation Schemas

class GetAlarmsIdQueryParams(BaseModel):
    """Query parameter validation for get_alarms_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class DeleteAlarmsIdQueryParams(BaseModel):
    """Query parameter validation for delete_alarms_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class GetEventsIdQueryParams(BaseModel):
    """Query parameter validation for get_events_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class DeleteEventsIdQueryParams(BaseModel):
    """Query parameter validation for delete_events_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class GetAutoReplyTemplatesIdQueryParams(BaseModel):
    """Query parameter validation for get_auto_reply_templates_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class DeleteAutoReplyTemplatesIdQueryParams(BaseModel):
    """Query parameter validation for delete_auto_reply_templates_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class GetEventWishHistoryIdQueryParams(BaseModel):
    """Query parameter validation for get_event_wish_history_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class DeleteEventWishHistoryIdQueryParams(BaseModel):
    """Query parameter validation for delete_event_wish_history_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class GetNotificationLogIdQueryParams(BaseModel):
    """Query parameter validation for get_notification_log_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class GetVoiceSessionsIdQueryParams(BaseModel):
    """Query parameter validation for get_voice_sessions_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class GetUiThemesIdQueryParams(BaseModel):
    """Query parameter validation for get_ui_themes_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class DeleteNotificationLogIdQueryParams(BaseModel):
    """Query parameter validation for delete_notification_log_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class DeleteUiThemesIdQueryParams(BaseModel):
    """Query parameter validation for delete_ui_themes_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class DeleteVoiceSessionsIdQueryParams(BaseModel):
    """Query parameter validation for delete_voice_sessions_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class GetUsersIdQueryParams(BaseModel):
    """Query parameter validation for get_users_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class GetRoutinesIdQueryParams(BaseModel):
    """Query parameter validation for get_routines_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class DeleteRoutinesIdQueryParams(BaseModel):
    """Query parameter validation for delete_routines_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class GetIslamicContentIdQueryParams(BaseModel):
    """Query parameter validation for get_islamic_content_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class DeleteIslamicContentIdQueryParams(BaseModel):
    """Query parameter validation for delete_islamic_content_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class GetGeneratedImagesIdQueryParams(BaseModel):
    """Query parameter validation for get_generated_images_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class DeleteGeneratedImagesIdQueryParams(BaseModel):
    """Query parameter validation for delete_generated_images_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class GetProfilesIdQueryParams(BaseModel):
    """Query parameter validation for get_profiles_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class DeleteProfilesIdQueryParams(BaseModel):
    """Query parameter validation for delete_profiles_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class GetHealthLogsIdQueryParams(BaseModel):
    """Query parameter validation for get_health_logs_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class GetPrayerTimingsIdQueryParams(BaseModel):
    """Query parameter validation for get_prayer_timings_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class GetRoutineStepsIdQueryParams(BaseModel):
    """Query parameter validation for get_routine_steps_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class DeletePrayerTimingsIdQueryParams(BaseModel):
    """Query parameter validation for delete_prayer_timings_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class DeleteUsersIdQueryParams(BaseModel):
    """Query parameter validation for delete_users_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class DeleteHealthLogsIdQueryParams(BaseModel):
    """Query parameter validation for delete_health_logs_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class DeleteRoutineStepsIdQueryParams(BaseModel):
    """Query parameter validation for delete_routine_steps_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True
