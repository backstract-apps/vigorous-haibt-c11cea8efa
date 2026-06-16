from sqlalchemy.orm import Session, aliased
from database import SessionLocal
from sqlalchemy import and_, or_
from typing import *
from loguru import logger
from fastapi import Request, UploadFile, HTTPException, status
from fastapi.responses import RedirectResponse, StreamingResponse
import models, schemas
import boto3
import jwt
from datetime import datetime, timezone, date, time
import requests
import math
import os
import json
import random
import asyncio
from pathlib import Path
from dotenv import load_dotenv
from agents import (
    Agent,
    Runner,
    RunConfig,
    ModelSettings,
    InputGuardrail,
    OutputGuardrail,
)
import agent_session_store as store


load_dotenv()


def convert_to_datetime(date_string):
    if date_string is None:
        return datetime.now()
    if not date_string.strip():
        return datetime.now()
    if "T" in date_string:
        try:
            return datetime.fromisoformat(date_string.replace("Z", "+00:00"))
        except ValueError:
            date_part = date_string.split("T")[0]
            try:
                return datetime.strptime(date_part, "%Y-%m-%d")
            except ValueError:
                return datetime.now()
    else:
        # Try to determine format based on first segment
        parts = date_string.split("-")
        if len(parts[0]) == 4:
            # Likely YYYY-MM-DD format
            try:
                return datetime.strptime(date_string, "%Y-%m-%d")
            except ValueError:
                return datetime.now()

        # Try DD-MM-YYYY format
        try:
            return datetime.strptime(date_string, "%d-%m-%Y")
        except ValueError:
            return datetime.now()

        # Fallback: try YYYY-MM-DD if not already tried
        if len(parts[0]) != 4:
            try:
                return datetime.strptime(date_string, "%Y-%m-%d")
            except ValueError:
                return datetime.now()

        return datetime.now()


class SessionStoreAdapter:

    def load_session(self, session_id: str) -> dict:
        return store.load_session_memory(session_id)

    def save_session(self, session_id: str, data: dict) -> None:
        store.save_session_memory(session_id, data)


_memory_adapter = SessionStoreAdapter()


async def agent_create_session(body: str):
    """Start a new chat session."""
    meta = store.create_session(title=body, session_id=body)
    return meta


async def agent_get_history(session_id: str):
    """Return the human-readable message history for a session."""
    if not store.get_session(session_id):
        raise HTTPException(404, "Session not found")
    messages = store.get_chat_history(session_id)
    return {"session_id": session_id, "messages": messages}


async def _agent_generate_title(
    first_message: str, run_config: RunConfig, agent: Agent
) -> str:
    """Ask the LLM for a short 4-word session title from the first user message."""
    try:
        result = await asyncio.wait_for(
            Runner.run(
                agent,
                f"Give a 4-word title (no quotes, no punctuation) that summarises this message: {first_message[:300]}",
                run_config=run_config,
            ),
            timeout=15,
        )
        title = str(result.final_output).strip()[:60]
        return title if title else first_message[:40]
    except Exception:
        return first_message[:40]


async def get_alarms(
    request: Request,
    db: Session,
):

    query = db.query(models.Alarms)

    alarms_all = query.all()
    alarms_all = (
        [new_data.to_dict() for new_data in alarms_all] if alarms_all else alarms_all
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"alarms_all": alarms_all},
    }
    return res


async def get_alarms_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.Alarms)
    query = query.filter(and_(models.Alarms.id == id))

    alarms_one = query.first()

    alarms_one = (
        (alarms_one.to_dict() if hasattr(alarms_one, "to_dict") else vars(alarms_one))
        if alarms_one
        else alarms_one
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"alarms_one": alarms_one},
    }
    return res


async def post_alarms(
    request: Request,
    db: Session,
    raw_data: schemas.PostAlarms,
):
    user_id: Union[int, float] = raw_data.user_id
    alarm_label: str = raw_data.alarm_label
    alarm_time: str = convert_to_datetime(raw_data.alarm_time)
    recurrence_days: str = raw_data.recurrence_days
    is_active: Union[int, float] = raw_data.is_active
    linked_routine_id: Union[int, float] = raw_data.linked_routine_id
    created_at_dt: str = convert_to_datetime(raw_data.created_at_dt)
    updated_at_dt: str = convert_to_datetime(raw_data.updated_at_dt)

    record_to_be_added = {
        "user_id": user_id,
        "is_active": is_active,
        "alarm_time": alarm_time,
        "alarm_label": alarm_label,
        "created_at_dt": created_at_dt,
        "updated_at_dt": updated_at_dt,
        "recurrence_days": recurrence_days,
        "linked_routine_id": linked_routine_id,
    }
    new_alarms = models.Alarms(**record_to_be_added)
    db.add(new_alarms)
    db.commit()
    db.refresh(new_alarms)
    alarms_inserted_record = new_alarms.to_dict()

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"alarms_inserted_record": alarms_inserted_record},
    }
    return res


async def put_alarms_id(
    request: Request,
    db: Session,
    raw_data: schemas.PutAlarmsId,
):
    id: str = raw_data.id
    user_id: Union[int, float] = raw_data.user_id
    alarm_label: str = raw_data.alarm_label
    alarm_time: str = convert_to_datetime(raw_data.alarm_time)
    recurrence_days: str = raw_data.recurrence_days
    is_active: Union[int, float] = raw_data.is_active
    linked_routine_id: Union[int, float] = raw_data.linked_routine_id
    created_at_dt: str = convert_to_datetime(raw_data.created_at_dt)
    updated_at_dt: str = convert_to_datetime(raw_data.updated_at_dt)

    query = db.query(models.Alarms)
    query = query.filter(and_(models.Alarms.id == id))
    alarms_edited_record = query.first()

    if alarms_edited_record:
        for key, value in {
            "id": id,
            "user_id": user_id,
            "is_active": is_active,
            "alarm_time": alarm_time,
            "alarm_label": alarm_label,
            "created_at_dt": created_at_dt,
            "updated_at_dt": updated_at_dt,
            "recurrence_days": recurrence_days,
            "linked_routine_id": linked_routine_id,
        }.items():
            setattr(alarms_edited_record, key, value)

        db.commit()

        db.refresh(alarms_edited_record)

        alarms_edited_record = (
            alarms_edited_record.to_dict()
            if hasattr(alarms_edited_record, "to_dict")
            else vars(alarms_edited_record)
        )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"alarms_edited_record": alarms_edited_record},
    }
    return res


async def delete_alarms_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.Alarms)
    query = query.filter(and_(models.Alarms.id == id))

    record_to_delete = query.first()
    if record_to_delete:
        db.delete(record_to_delete)
        db.commit()
        alarms_deleted = record_to_delete.to_dict()
    else:
        alarms_deleted = record_to_delete

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"alarms_deleted": alarms_deleted},
    }
    return res


async def get_routine_steps(
    request: Request,
    db: Session,
):

    query = db.query(models.RoutineSteps)

    routine_steps_all = query.all()
    routine_steps_all = (
        [new_data.to_dict() for new_data in routine_steps_all]
        if routine_steps_all
        else routine_steps_all
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"routine_steps_all": routine_steps_all},
    }
    return res


async def get_events(
    request: Request,
    db: Session,
):

    query = db.query(models.Events)

    events_all = query.all()
    events_all = (
        [new_data.to_dict() for new_data in events_all] if events_all else events_all
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"events_all": events_all},
    }
    return res


async def get_events_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.Events)
    query = query.filter(and_(models.Events.id == id))

    events_one = query.first()

    events_one = (
        (events_one.to_dict() if hasattr(events_one, "to_dict") else vars(events_one))
        if events_one
        else events_one
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"events_one": events_one},
    }
    return res


async def post_events(
    request: Request,
    db: Session,
    raw_data: schemas.PostEvents,
):
    user_id: Union[int, float] = raw_data.user_id
    event_name: str = raw_data.event_name
    event_date_dt: str = convert_to_datetime(raw_data.event_date_dt)
    event_type: str = raw_data.event_type
    recurrence: str = raw_data.recurrence
    wish_sent_at_dt: str = convert_to_datetime(raw_data.wish_sent_at_dt)
    notes: str = raw_data.notes
    created_at_dt: str = convert_to_datetime(raw_data.created_at_dt)
    updated_at_dt: str = convert_to_datetime(raw_data.updated_at_dt)

    record_to_be_added = {
        "notes": notes,
        "user_id": user_id,
        "event_name": event_name,
        "event_type": event_type,
        "recurrence": recurrence,
        "created_at_dt": created_at_dt,
        "event_date_dt": event_date_dt,
        "updated_at_dt": updated_at_dt,
        "wish_sent_at_dt": wish_sent_at_dt,
    }
    new_events = models.Events(**record_to_be_added)
    db.add(new_events)
    db.commit()
    db.refresh(new_events)
    events_inserted_record = new_events.to_dict()

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"events_inserted_record": events_inserted_record},
    }
    return res


async def put_events_id(
    request: Request,
    db: Session,
    raw_data: schemas.PutEventsId,
):
    id: str = raw_data.id
    user_id: Union[int, float] = raw_data.user_id
    event_name: str = raw_data.event_name
    event_date_dt: str = convert_to_datetime(raw_data.event_date_dt)
    event_type: str = raw_data.event_type
    recurrence: str = raw_data.recurrence
    wish_sent_at_dt: str = convert_to_datetime(raw_data.wish_sent_at_dt)
    notes: str = raw_data.notes
    created_at_dt: str = convert_to_datetime(raw_data.created_at_dt)
    updated_at_dt: str = convert_to_datetime(raw_data.updated_at_dt)

    query = db.query(models.Events)
    query = query.filter(and_(models.Events.id == id))
    events_edited_record = query.first()

    if events_edited_record:
        for key, value in {
            "id": id,
            "notes": notes,
            "user_id": user_id,
            "event_name": event_name,
            "event_type": event_type,
            "recurrence": recurrence,
            "created_at_dt": created_at_dt,
            "event_date_dt": event_date_dt,
            "updated_at_dt": updated_at_dt,
            "wish_sent_at_dt": wish_sent_at_dt,
        }.items():
            setattr(events_edited_record, key, value)

        db.commit()

        db.refresh(events_edited_record)

        events_edited_record = (
            events_edited_record.to_dict()
            if hasattr(events_edited_record, "to_dict")
            else vars(events_edited_record)
        )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"events_edited_record": events_edited_record},
    }
    return res


async def delete_events_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.Events)
    query = query.filter(and_(models.Events.id == id))

    record_to_delete = query.first()
    if record_to_delete:
        db.delete(record_to_delete)
        db.commit()
        events_deleted = record_to_delete.to_dict()
    else:
        events_deleted = record_to_delete

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"events_deleted": events_deleted},
    }
    return res


async def get_islamic_content(
    request: Request,
    db: Session,
):

    query = db.query(models.IslamicContent)

    islamic_content_all = query.all()
    islamic_content_all = (
        [new_data.to_dict() for new_data in islamic_content_all]
        if islamic_content_all
        else islamic_content_all
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"islamic_content_all": islamic_content_all},
    }
    return res


async def get_auto_reply_templates(
    request: Request,
    db: Session,
):

    query = db.query(models.AutoReplyTemplates)

    auto_reply_templates_all = query.all()
    auto_reply_templates_all = (
        [new_data.to_dict() for new_data in auto_reply_templates_all]
        if auto_reply_templates_all
        else auto_reply_templates_all
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"auto_reply_templates_all": auto_reply_templates_all},
    }
    return res


async def get_auto_reply_templates_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.AutoReplyTemplates)
    query = query.filter(and_(models.AutoReplyTemplates.id == id))

    auto_reply_templates_one = query.first()

    auto_reply_templates_one = (
        (
            auto_reply_templates_one.to_dict()
            if hasattr(auto_reply_templates_one, "to_dict")
            else vars(auto_reply_templates_one)
        )
        if auto_reply_templates_one
        else auto_reply_templates_one
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"auto_reply_templates_one": auto_reply_templates_one},
    }
    return res


async def post_auto_reply_templates(
    request: Request,
    db: Session,
    raw_data: schemas.PostAutoReplyTemplates,
):
    user_id: Union[int, float] = raw_data.user_id
    template_name: str = raw_data.template_name
    trigger_condition: str = raw_data.trigger_condition
    reply_text: str = raw_data.reply_text
    language: str = raw_data.language
    is_active: Union[int, float] = raw_data.is_active
    created_at_dt: str = convert_to_datetime(raw_data.created_at_dt)
    updated_at_dt: str = convert_to_datetime(raw_data.updated_at_dt)

    record_to_be_added = {
        "user_id": user_id,
        "language": language,
        "is_active": is_active,
        "reply_text": reply_text,
        "created_at_dt": created_at_dt,
        "template_name": template_name,
        "updated_at_dt": updated_at_dt,
        "trigger_condition": trigger_condition,
    }
    new_auto_reply_templates = models.AutoReplyTemplates(**record_to_be_added)
    db.add(new_auto_reply_templates)
    db.commit()
    db.refresh(new_auto_reply_templates)
    auto_reply_templates_inserted_record = new_auto_reply_templates.to_dict()

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {
            "auto_reply_templates_inserted_record": auto_reply_templates_inserted_record
        },
    }
    return res


async def put_auto_reply_templates_id(
    request: Request,
    db: Session,
    raw_data: schemas.PutAutoReplyTemplatesId,
):
    id: str = raw_data.id
    user_id: Union[int, float] = raw_data.user_id
    template_name: str = raw_data.template_name
    trigger_condition: str = raw_data.trigger_condition
    reply_text: str = raw_data.reply_text
    language: str = raw_data.language
    is_active: Union[int, float] = raw_data.is_active
    created_at_dt: str = convert_to_datetime(raw_data.created_at_dt)
    updated_at_dt: str = convert_to_datetime(raw_data.updated_at_dt)

    query = db.query(models.AutoReplyTemplates)
    query = query.filter(and_(models.AutoReplyTemplates.id == id))
    auto_reply_templates_edited_record = query.first()

    if auto_reply_templates_edited_record:
        for key, value in {
            "id": id,
            "user_id": user_id,
            "language": language,
            "is_active": is_active,
            "reply_text": reply_text,
            "created_at_dt": created_at_dt,
            "template_name": template_name,
            "updated_at_dt": updated_at_dt,
            "trigger_condition": trigger_condition,
        }.items():
            setattr(auto_reply_templates_edited_record, key, value)

        db.commit()

        db.refresh(auto_reply_templates_edited_record)

        auto_reply_templates_edited_record = (
            auto_reply_templates_edited_record.to_dict()
            if hasattr(auto_reply_templates_edited_record, "to_dict")
            else vars(auto_reply_templates_edited_record)
        )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {
            "auto_reply_templates_edited_record": auto_reply_templates_edited_record
        },
    }
    return res


async def delete_auto_reply_templates_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.AutoReplyTemplates)
    query = query.filter(and_(models.AutoReplyTemplates.id == id))

    record_to_delete = query.first()
    if record_to_delete:
        db.delete(record_to_delete)
        db.commit()
        auto_reply_templates_deleted = record_to_delete.to_dict()
    else:
        auto_reply_templates_deleted = record_to_delete

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"auto_reply_templates_deleted": auto_reply_templates_deleted},
    }
    return res


async def get_event_wish_history(
    request: Request,
    db: Session,
):

    query = db.query(models.EventWishHistory)

    event_wish_history_all = query.all()
    event_wish_history_all = (
        [new_data.to_dict() for new_data in event_wish_history_all]
        if event_wish_history_all
        else event_wish_history_all
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"event_wish_history_all": event_wish_history_all},
    }
    return res


async def get_event_wish_history_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.EventWishHistory)
    query = query.filter(and_(models.EventWishHistory.id == id))

    event_wish_history_one = query.first()

    event_wish_history_one = (
        (
            event_wish_history_one.to_dict()
            if hasattr(event_wish_history_one, "to_dict")
            else vars(event_wish_history_one)
        )
        if event_wish_history_one
        else event_wish_history_one
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"event_wish_history_one": event_wish_history_one},
    }
    return res


async def post_event_wish_history(
    request: Request,
    db: Session,
    raw_data: schemas.PostEventWishHistory,
):
    event_id: Union[int, float] = raw_data.event_id
    user_id: Union[int, float] = raw_data.user_id
    wish_message: str = raw_data.wish_message
    delivery_channel: str = raw_data.delivery_channel
    sent_at_dt: str = convert_to_datetime(raw_data.sent_at_dt)
    active_theme_key: str = raw_data.active_theme_key

    record_to_be_added = {
        "user_id": user_id,
        "event_id": event_id,
        "sent_at_dt": sent_at_dt,
        "wish_message": wish_message,
        "active_theme_key": active_theme_key,
        "delivery_channel": delivery_channel,
    }
    new_event_wish_history = models.EventWishHistory(**record_to_be_added)
    db.add(new_event_wish_history)
    db.commit()
    db.refresh(new_event_wish_history)
    event_wish_history_inserted_record = new_event_wish_history.to_dict()

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {
            "event_wish_history_inserted_record": event_wish_history_inserted_record
        },
    }
    return res


async def put_event_wish_history_id(
    request: Request,
    db: Session,
    raw_data: schemas.PutEventWishHistoryId,
):
    id: str = raw_data.id
    event_id: Union[int, float] = raw_data.event_id
    user_id: Union[int, float] = raw_data.user_id
    wish_message: str = raw_data.wish_message
    delivery_channel: str = raw_data.delivery_channel
    sent_at_dt: str = convert_to_datetime(raw_data.sent_at_dt)
    active_theme_key: str = raw_data.active_theme_key

    query = db.query(models.EventWishHistory)
    query = query.filter(and_(models.EventWishHistory.id == id))
    event_wish_history_edited_record = query.first()

    if event_wish_history_edited_record:
        for key, value in {
            "id": id,
            "user_id": user_id,
            "event_id": event_id,
            "sent_at_dt": sent_at_dt,
            "wish_message": wish_message,
            "active_theme_key": active_theme_key,
            "delivery_channel": delivery_channel,
        }.items():
            setattr(event_wish_history_edited_record, key, value)

        db.commit()

        db.refresh(event_wish_history_edited_record)

        event_wish_history_edited_record = (
            event_wish_history_edited_record.to_dict()
            if hasattr(event_wish_history_edited_record, "to_dict")
            else vars(event_wish_history_edited_record)
        )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"event_wish_history_edited_record": event_wish_history_edited_record},
    }
    return res


async def delete_event_wish_history_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.EventWishHistory)
    query = query.filter(and_(models.EventWishHistory.id == id))

    record_to_delete = query.first()
    if record_to_delete:
        db.delete(record_to_delete)
        db.commit()
        event_wish_history_deleted = record_to_delete.to_dict()
    else:
        event_wish_history_deleted = record_to_delete

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"event_wish_history_deleted": event_wish_history_deleted},
    }
    return res


async def get_voice_sessions(
    request: Request,
    db: Session,
):

    query = db.query(models.VoiceSessions)

    voice_sessions_all = query.all()
    voice_sessions_all = (
        [new_data.to_dict() for new_data in voice_sessions_all]
        if voice_sessions_all
        else voice_sessions_all
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"voice_sessions_all": voice_sessions_all},
    }
    return res


async def get_notification_log(
    request: Request,
    db: Session,
):

    query = db.query(models.NotificationLog)

    notification_log_all = query.all()
    notification_log_all = (
        [new_data.to_dict() for new_data in notification_log_all]
        if notification_log_all
        else notification_log_all
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"notification_log_all": notification_log_all},
    }
    return res


async def get_ui_themes(
    request: Request,
    db: Session,
):

    query = db.query(models.UiThemes)

    ui_themes_all = query.all()
    ui_themes_all = (
        [new_data.to_dict() for new_data in ui_themes_all]
        if ui_themes_all
        else ui_themes_all
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"ui_themes_all": ui_themes_all},
    }
    return res


async def get_notification_log_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.NotificationLog)
    query = query.filter(and_(models.NotificationLog.id == id))

    notification_log_one = query.first()

    notification_log_one = (
        (
            notification_log_one.to_dict()
            if hasattr(notification_log_one, "to_dict")
            else vars(notification_log_one)
        )
        if notification_log_one
        else notification_log_one
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"notification_log_one": notification_log_one},
    }
    return res


async def post_notification_log(
    request: Request,
    db: Session,
    raw_data: schemas.PostNotificationLog,
):
    user_id: Union[int, float] = raw_data.user_id
    notification_type: str = raw_data.notification_type
    title: str = raw_data.title
    body: str = raw_data.body
    is_read: Union[int, float] = raw_data.is_read
    sent_at_dt: str = convert_to_datetime(raw_data.sent_at_dt)
    read_at_dt: str = convert_to_datetime(raw_data.read_at_dt)

    record_to_be_added = {
        "body": body,
        "title": title,
        "is_read": is_read,
        "user_id": user_id,
        "read_at_dt": read_at_dt,
        "sent_at_dt": sent_at_dt,
        "notification_type": notification_type,
    }
    new_notification_log = models.NotificationLog(**record_to_be_added)
    db.add(new_notification_log)
    db.commit()
    db.refresh(new_notification_log)
    notification_log_inserted_record = new_notification_log.to_dict()

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"notification_log_inserted_record": notification_log_inserted_record},
    }
    return res


async def get_voice_sessions_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.VoiceSessions)
    query = query.filter(and_(models.VoiceSessions.id == id))

    voice_sessions_one = query.first()

    voice_sessions_one = (
        (
            voice_sessions_one.to_dict()
            if hasattr(voice_sessions_one, "to_dict")
            else vars(voice_sessions_one)
        )
        if voice_sessions_one
        else voice_sessions_one
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"voice_sessions_one": voice_sessions_one},
    }
    return res


async def post_voice_sessions(
    request: Request,
    db: Session,
    raw_data: schemas.PostVoiceSessions,
):
    user_id: Union[int, float] = raw_data.user_id
    session_start_dt: str = convert_to_datetime(raw_data.session_start_dt)
    session_end_dt: str = convert_to_datetime(raw_data.session_end_dt)
    detected_mood: str = raw_data.detected_mood
    language_used: str = raw_data.language_used
    active_theme_key: str = raw_data.active_theme_key
    transcript: str = raw_data.transcript
    created_at_dt: str = convert_to_datetime(raw_data.created_at_dt)

    record_to_be_added = {
        "user_id": user_id,
        "transcript": transcript,
        "created_at_dt": created_at_dt,
        "detected_mood": detected_mood,
        "language_used": language_used,
        "session_end_dt": session_end_dt,
        "active_theme_key": active_theme_key,
        "session_start_dt": session_start_dt,
    }
    new_voice_sessions = models.VoiceSessions(**record_to_be_added)
    db.add(new_voice_sessions)
    db.commit()
    db.refresh(new_voice_sessions)
    voice_sessions_inserted_record = new_voice_sessions.to_dict()

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"voice_sessions_inserted_record": voice_sessions_inserted_record},
    }
    return res


async def put_voice_sessions_id(
    request: Request,
    db: Session,
    raw_data: schemas.PutVoiceSessionsId,
):
    id: str = raw_data.id
    user_id: Union[int, float] = raw_data.user_id
    session_start_dt: str = convert_to_datetime(raw_data.session_start_dt)
    session_end_dt: str = convert_to_datetime(raw_data.session_end_dt)
    detected_mood: str = raw_data.detected_mood
    language_used: str = raw_data.language_used
    active_theme_key: str = raw_data.active_theme_key
    transcript: str = raw_data.transcript
    created_at_dt: str = convert_to_datetime(raw_data.created_at_dt)

    query = db.query(models.VoiceSessions)
    query = query.filter(and_(models.VoiceSessions.id == id))
    voice_sessions_edited_record = query.first()

    if voice_sessions_edited_record:
        for key, value in {
            "id": id,
            "user_id": user_id,
            "transcript": transcript,
            "created_at_dt": created_at_dt,
            "detected_mood": detected_mood,
            "language_used": language_used,
            "session_end_dt": session_end_dt,
            "active_theme_key": active_theme_key,
            "session_start_dt": session_start_dt,
        }.items():
            setattr(voice_sessions_edited_record, key, value)

        db.commit()

        db.refresh(voice_sessions_edited_record)

        voice_sessions_edited_record = (
            voice_sessions_edited_record.to_dict()
            if hasattr(voice_sessions_edited_record, "to_dict")
            else vars(voice_sessions_edited_record)
        )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"voice_sessions_edited_record": voice_sessions_edited_record},
    }
    return res


async def get_ui_themes_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.UiThemes)
    query = query.filter(and_(models.UiThemes.id == id))

    ui_themes_one = query.first()

    ui_themes_one = (
        (
            ui_themes_one.to_dict()
            if hasattr(ui_themes_one, "to_dict")
            else vars(ui_themes_one)
        )
        if ui_themes_one
        else ui_themes_one
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"ui_themes_one": ui_themes_one},
    }
    return res


async def post_ui_themes(
    request: Request,
    db: Session,
    raw_data: schemas.PostUiThemes,
):
    theme_key: str = raw_data.theme_key
    theme_name: str = raw_data.theme_name
    primary_color: str = raw_data.primary_color
    accent_color: str = raw_data.accent_color
    background_color: str = raw_data.background_color
    surface_color: str = raw_data.surface_color
    emotional_mode: str = raw_data.emotional_mode
    maya_tone_descriptor: str = raw_data.maya_tone_descriptor
    is_custom: Union[int, float] = raw_data.is_custom
    created_at_dt: str = convert_to_datetime(raw_data.created_at_dt)

    record_to_be_added = {
        "is_custom": is_custom,
        "theme_key": theme_key,
        "theme_name": theme_name,
        "accent_color": accent_color,
        "created_at_dt": created_at_dt,
        "primary_color": primary_color,
        "surface_color": surface_color,
        "emotional_mode": emotional_mode,
        "background_color": background_color,
        "maya_tone_descriptor": maya_tone_descriptor,
    }
    new_ui_themes = models.UiThemes(**record_to_be_added)
    db.add(new_ui_themes)
    db.commit()
    db.refresh(new_ui_themes)
    ui_themes_inserted_record = new_ui_themes.to_dict()

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"ui_themes_inserted_record": ui_themes_inserted_record},
    }
    return res


async def put_ui_themes_id(
    request: Request,
    db: Session,
    raw_data: schemas.PutUiThemesId,
):
    id: str = raw_data.id
    theme_key: str = raw_data.theme_key
    theme_name: str = raw_data.theme_name
    primary_color: str = raw_data.primary_color
    accent_color: str = raw_data.accent_color
    background_color: str = raw_data.background_color
    surface_color: str = raw_data.surface_color
    emotional_mode: str = raw_data.emotional_mode
    maya_tone_descriptor: str = raw_data.maya_tone_descriptor
    is_custom: Union[int, float] = raw_data.is_custom
    created_at_dt: str = convert_to_datetime(raw_data.created_at_dt)

    query = db.query(models.UiThemes)
    query = query.filter(and_(models.UiThemes.id == id))
    ui_themes_edited_record = query.first()

    if ui_themes_edited_record:
        for key, value in {
            "id": id,
            "is_custom": is_custom,
            "theme_key": theme_key,
            "theme_name": theme_name,
            "accent_color": accent_color,
            "created_at_dt": created_at_dt,
            "primary_color": primary_color,
            "surface_color": surface_color,
            "emotional_mode": emotional_mode,
            "background_color": background_color,
            "maya_tone_descriptor": maya_tone_descriptor,
        }.items():
            setattr(ui_themes_edited_record, key, value)

        db.commit()

        db.refresh(ui_themes_edited_record)

        ui_themes_edited_record = (
            ui_themes_edited_record.to_dict()
            if hasattr(ui_themes_edited_record, "to_dict")
            else vars(ui_themes_edited_record)
        )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"ui_themes_edited_record": ui_themes_edited_record},
    }
    return res


async def put_notification_log_id(
    request: Request,
    db: Session,
    raw_data: schemas.PutNotificationLogId,
):
    id: str = raw_data.id
    user_id: Union[int, float] = raw_data.user_id
    notification_type: str = raw_data.notification_type
    title: str = raw_data.title
    body: str = raw_data.body
    is_read: Union[int, float] = raw_data.is_read
    sent_at_dt: str = convert_to_datetime(raw_data.sent_at_dt)
    read_at_dt: str = convert_to_datetime(raw_data.read_at_dt)

    query = db.query(models.NotificationLog)
    query = query.filter(and_(models.NotificationLog.id == id))
    notification_log_edited_record = query.first()

    if notification_log_edited_record:
        for key, value in {
            "id": id,
            "body": body,
            "title": title,
            "is_read": is_read,
            "user_id": user_id,
            "read_at_dt": read_at_dt,
            "sent_at_dt": sent_at_dt,
            "notification_type": notification_type,
        }.items():
            setattr(notification_log_edited_record, key, value)

        db.commit()

        db.refresh(notification_log_edited_record)

        notification_log_edited_record = (
            notification_log_edited_record.to_dict()
            if hasattr(notification_log_edited_record, "to_dict")
            else vars(notification_log_edited_record)
        )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"notification_log_edited_record": notification_log_edited_record},
    }
    return res


async def delete_notification_log_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.NotificationLog)
    query = query.filter(and_(models.NotificationLog.id == id))

    record_to_delete = query.first()
    if record_to_delete:
        db.delete(record_to_delete)
        db.commit()
        notification_log_deleted = record_to_delete.to_dict()
    else:
        notification_log_deleted = record_to_delete

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"notification_log_deleted": notification_log_deleted},
    }
    return res


async def delete_ui_themes_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.UiThemes)
    query = query.filter(and_(models.UiThemes.id == id))

    record_to_delete = query.first()
    if record_to_delete:
        db.delete(record_to_delete)
        db.commit()
        ui_themes_deleted = record_to_delete.to_dict()
    else:
        ui_themes_deleted = record_to_delete

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"ui_themes_deleted": ui_themes_deleted},
    }
    return res


async def delete_voice_sessions_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.VoiceSessions)
    query = query.filter(and_(models.VoiceSessions.id == id))

    record_to_delete = query.first()
    if record_to_delete:
        db.delete(record_to_delete)
        db.commit()
        voice_sessions_deleted = record_to_delete.to_dict()
    else:
        voice_sessions_deleted = record_to_delete

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"voice_sessions_deleted": voice_sessions_deleted},
    }
    return res


async def get_users(
    request: Request,
    db: Session,
):

    query = db.query(models.Users)

    users_all = query.all()
    users_all = (
        [new_data.to_dict() for new_data in users_all] if users_all else users_all
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"users_all": users_all},
    }
    return res


async def get_users_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.Users)
    query = query.filter(and_(models.Users.id == id))

    users_one = query.first()

    users_one = (
        (users_one.to_dict() if hasattr(users_one, "to_dict") else vars(users_one))
        if users_one
        else users_one
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"users_one": users_one},
    }
    return res


async def post_users(
    request: Request,
    db: Session,
    raw_data: schemas.PostUsers,
):
    email: str = raw_data.email
    password: str = raw_data.password
    created_at_dt: str = convert_to_datetime(raw_data.created_at_dt)

    record_to_be_added = {
        "email": email,
        "password": password,
        "created_at_dt": created_at_dt,
    }
    new_users = models.Users(**record_to_be_added)
    db.add(new_users)
    db.commit()
    db.refresh(new_users)
    users_inserted_record = new_users.to_dict()

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"users_inserted_record": users_inserted_record},
    }
    return res


async def get_routines(
    request: Request,
    db: Session,
):

    query = db.query(models.Routines)

    routines_all = query.all()
    routines_all = (
        [new_data.to_dict() for new_data in routines_all]
        if routines_all
        else routines_all
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"routines_all": routines_all},
    }
    return res


async def get_routines_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.Routines)
    query = query.filter(and_(models.Routines.id == id))

    routines_one = query.first()

    routines_one = (
        (
            routines_one.to_dict()
            if hasattr(routines_one, "to_dict")
            else vars(routines_one)
        )
        if routines_one
        else routines_one
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"routines_one": routines_one},
    }
    return res


async def post_routines(
    request: Request,
    db: Session,
    raw_data: schemas.PostRoutines,
):
    user_id: Union[int, float] = raw_data.user_id
    routine_name: str = raw_data.routine_name
    routine_type: str = raw_data.routine_type
    is_active: Union[int, float] = raw_data.is_active
    created_at_dt: str = convert_to_datetime(raw_data.created_at_dt)
    updated_at_dt: str = convert_to_datetime(raw_data.updated_at_dt)

    record_to_be_added = {
        "user_id": user_id,
        "is_active": is_active,
        "routine_name": routine_name,
        "routine_type": routine_type,
        "created_at_dt": created_at_dt,
        "updated_at_dt": updated_at_dt,
    }
    new_routines = models.Routines(**record_to_be_added)
    db.add(new_routines)
    db.commit()
    db.refresh(new_routines)
    routines_inserted_record = new_routines.to_dict()

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"routines_inserted_record": routines_inserted_record},
    }
    return res


async def put_routines_id(
    request: Request,
    db: Session,
    raw_data: schemas.PutRoutinesId,
):
    id: str = raw_data.id
    user_id: Union[int, float] = raw_data.user_id
    routine_name: str = raw_data.routine_name
    routine_type: str = raw_data.routine_type
    is_active: Union[int, float] = raw_data.is_active
    created_at_dt: str = convert_to_datetime(raw_data.created_at_dt)
    updated_at_dt: str = convert_to_datetime(raw_data.updated_at_dt)

    query = db.query(models.Routines)
    query = query.filter(and_(models.Routines.id == id))
    routines_edited_record = query.first()

    if routines_edited_record:
        for key, value in {
            "id": id,
            "user_id": user_id,
            "is_active": is_active,
            "routine_name": routine_name,
            "routine_type": routine_type,
            "created_at_dt": created_at_dt,
            "updated_at_dt": updated_at_dt,
        }.items():
            setattr(routines_edited_record, key, value)

        db.commit()

        db.refresh(routines_edited_record)

        routines_edited_record = (
            routines_edited_record.to_dict()
            if hasattr(routines_edited_record, "to_dict")
            else vars(routines_edited_record)
        )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"routines_edited_record": routines_edited_record},
    }
    return res


async def delete_routines_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.Routines)
    query = query.filter(and_(models.Routines.id == id))

    record_to_delete = query.first()
    if record_to_delete:
        db.delete(record_to_delete)
        db.commit()
        routines_deleted = record_to_delete.to_dict()
    else:
        routines_deleted = record_to_delete

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"routines_deleted": routines_deleted},
    }
    return res


async def get_islamic_content_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.IslamicContent)
    query = query.filter(and_(models.IslamicContent.id == id))

    islamic_content_one = query.first()

    islamic_content_one = (
        (
            islamic_content_one.to_dict()
            if hasattr(islamic_content_one, "to_dict")
            else vars(islamic_content_one)
        )
        if islamic_content_one
        else islamic_content_one
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"islamic_content_one": islamic_content_one},
    }
    return res


async def post_islamic_content(
    request: Request,
    db: Session,
    raw_data: schemas.PostIslamicContent,
):
    content_type: str = raw_data.content_type
    surah_number: Union[int, float] = raw_data.surah_number
    ayah_number: Union[int, float] = raw_data.ayah_number
    arabic_text: str = raw_data.arabic_text
    urdu_text: str = raw_data.urdu_text
    english_text: str = raw_data.english_text
    source_book: str = raw_data.source_book
    is_offline_cached: Union[int, float] = raw_data.is_offline_cached
    created_at_dt: str = convert_to_datetime(raw_data.created_at_dt)

    record_to_be_added = {
        "urdu_text": urdu_text,
        "arabic_text": arabic_text,
        "ayah_number": ayah_number,
        "source_book": source_book,
        "content_type": content_type,
        "english_text": english_text,
        "surah_number": surah_number,
        "created_at_dt": created_at_dt,
        "is_offline_cached": is_offline_cached,
    }
    new_islamic_content = models.IslamicContent(**record_to_be_added)
    db.add(new_islamic_content)
    db.commit()
    db.refresh(new_islamic_content)
    islamic_content_inserted_record = new_islamic_content.to_dict()

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"islamic_content_inserted_record": islamic_content_inserted_record},
    }
    return res


async def put_islamic_content_id(
    request: Request,
    db: Session,
    raw_data: schemas.PutIslamicContentId,
):
    id: str = raw_data.id
    content_type: str = raw_data.content_type
    surah_number: Union[int, float] = raw_data.surah_number
    ayah_number: Union[int, float] = raw_data.ayah_number
    arabic_text: str = raw_data.arabic_text
    urdu_text: str = raw_data.urdu_text
    english_text: str = raw_data.english_text
    source_book: str = raw_data.source_book
    is_offline_cached: Union[int, float] = raw_data.is_offline_cached
    created_at_dt: str = convert_to_datetime(raw_data.created_at_dt)

    query = db.query(models.IslamicContent)
    query = query.filter(and_(models.IslamicContent.id == id))
    islamic_content_edited_record = query.first()

    if islamic_content_edited_record:
        for key, value in {
            "id": id,
            "urdu_text": urdu_text,
            "arabic_text": arabic_text,
            "ayah_number": ayah_number,
            "source_book": source_book,
            "content_type": content_type,
            "english_text": english_text,
            "surah_number": surah_number,
            "created_at_dt": created_at_dt,
            "is_offline_cached": is_offline_cached,
        }.items():
            setattr(islamic_content_edited_record, key, value)

        db.commit()

        db.refresh(islamic_content_edited_record)

        islamic_content_edited_record = (
            islamic_content_edited_record.to_dict()
            if hasattr(islamic_content_edited_record, "to_dict")
            else vars(islamic_content_edited_record)
        )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"islamic_content_edited_record": islamic_content_edited_record},
    }
    return res


async def delete_islamic_content_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.IslamicContent)
    query = query.filter(and_(models.IslamicContent.id == id))

    record_to_delete = query.first()
    if record_to_delete:
        db.delete(record_to_delete)
        db.commit()
        islamic_content_deleted = record_to_delete.to_dict()
    else:
        islamic_content_deleted = record_to_delete

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"islamic_content_deleted": islamic_content_deleted},
    }
    return res


async def get_generated_images(
    request: Request,
    db: Session,
):

    query = db.query(models.GeneratedImages)

    generated_images_all = query.all()
    generated_images_all = (
        [new_data.to_dict() for new_data in generated_images_all]
        if generated_images_all
        else generated_images_all
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"generated_images_all": generated_images_all},
    }
    return res


async def get_generated_images_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.GeneratedImages)
    query = query.filter(and_(models.GeneratedImages.id == id))

    generated_images_one = query.first()

    generated_images_one = (
        (
            generated_images_one.to_dict()
            if hasattr(generated_images_one, "to_dict")
            else vars(generated_images_one)
        )
        if generated_images_one
        else generated_images_one
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"generated_images_one": generated_images_one},
    }
    return res


async def post_generated_images(
    request: Request,
    db: Session,
    raw_data: schemas.PostGeneratedImages,
):
    user_id: Union[int, float] = raw_data.user_id
    image_type: str = raw_data.image_type
    prompt_text: str = raw_data.prompt_text
    image_url: str = raw_data.image_url
    active_theme_key: str = raw_data.active_theme_key
    created_at_dt: str = convert_to_datetime(raw_data.created_at_dt)

    record_to_be_added = {
        "user_id": user_id,
        "image_url": image_url,
        "image_type": image_type,
        "prompt_text": prompt_text,
        "created_at_dt": created_at_dt,
        "active_theme_key": active_theme_key,
    }
    new_generated_images = models.GeneratedImages(**record_to_be_added)
    db.add(new_generated_images)
    db.commit()
    db.refresh(new_generated_images)
    generated_images_inserted_record = new_generated_images.to_dict()

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"generated_images_inserted_record": generated_images_inserted_record},
    }
    return res


async def put_generated_images_id(
    request: Request,
    db: Session,
    raw_data: schemas.PutGeneratedImagesId,
):
    id: str = raw_data.id
    user_id: Union[int, float] = raw_data.user_id
    image_type: str = raw_data.image_type
    prompt_text: str = raw_data.prompt_text
    image_url: str = raw_data.image_url
    active_theme_key: str = raw_data.active_theme_key
    created_at_dt: str = convert_to_datetime(raw_data.created_at_dt)

    query = db.query(models.GeneratedImages)
    query = query.filter(and_(models.GeneratedImages.id == id))
    generated_images_edited_record = query.first()

    if generated_images_edited_record:
        for key, value in {
            "id": id,
            "user_id": user_id,
            "image_url": image_url,
            "image_type": image_type,
            "prompt_text": prompt_text,
            "created_at_dt": created_at_dt,
            "active_theme_key": active_theme_key,
        }.items():
            setattr(generated_images_edited_record, key, value)

        db.commit()

        db.refresh(generated_images_edited_record)

        generated_images_edited_record = (
            generated_images_edited_record.to_dict()
            if hasattr(generated_images_edited_record, "to_dict")
            else vars(generated_images_edited_record)
        )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"generated_images_edited_record": generated_images_edited_record},
    }
    return res


async def delete_generated_images_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.GeneratedImages)
    query = query.filter(and_(models.GeneratedImages.id == id))

    record_to_delete = query.first()
    if record_to_delete:
        db.delete(record_to_delete)
        db.commit()
        generated_images_deleted = record_to_delete.to_dict()
    else:
        generated_images_deleted = record_to_delete

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"generated_images_deleted": generated_images_deleted},
    }
    return res


async def get_profiles(
    request: Request,
    db: Session,
):

    query = db.query(models.Profiles)

    profiles_all = query.all()
    profiles_all = (
        [new_data.to_dict() for new_data in profiles_all]
        if profiles_all
        else profiles_all
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"profiles_all": profiles_all},
    }
    return res


async def get_profiles_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.Profiles)
    query = query.filter(and_(models.Profiles.id == id))

    profiles_one = query.first()

    profiles_one = (
        (
            profiles_one.to_dict()
            if hasattr(profiles_one, "to_dict")
            else vars(profiles_one)
        )
        if profiles_one
        else profiles_one
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"profiles_one": profiles_one},
    }
    return res


async def post_profiles(
    request: Request,
    db: Session,
    raw_data: schemas.PostProfiles,
):
    user_id: Union[int, float] = raw_data.user_id
    name: str = raw_data.name
    preferred_language: str = raw_data.preferred_language
    active_theme: str = raw_data.active_theme
    emotional_mode: str = raw_data.emotional_mode
    location_coords: str = raw_data.location_coords
    created_at_dt: str = convert_to_datetime(raw_data.created_at_dt)
    updated_at_dt: str = convert_to_datetime(raw_data.updated_at_dt)

    record_to_be_added = {
        "name": name,
        "user_id": user_id,
        "active_theme": active_theme,
        "created_at_dt": created_at_dt,
        "updated_at_dt": updated_at_dt,
        "emotional_mode": emotional_mode,
        "location_coords": location_coords,
        "preferred_language": preferred_language,
    }
    new_profiles = models.Profiles(**record_to_be_added)
    db.add(new_profiles)
    db.commit()
    db.refresh(new_profiles)
    profiles_inserted_record = new_profiles.to_dict()

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"profiles_inserted_record": profiles_inserted_record},
    }
    return res


async def put_profiles_id(
    request: Request,
    db: Session,
    raw_data: schemas.PutProfilesId,
):
    id: str = raw_data.id
    user_id: Union[int, float] = raw_data.user_id
    name: str = raw_data.name
    preferred_language: str = raw_data.preferred_language
    active_theme: str = raw_data.active_theme
    emotional_mode: str = raw_data.emotional_mode
    location_coords: str = raw_data.location_coords
    created_at_dt: str = convert_to_datetime(raw_data.created_at_dt)
    updated_at_dt: str = convert_to_datetime(raw_data.updated_at_dt)

    query = db.query(models.Profiles)
    query = query.filter(and_(models.Profiles.id == id))
    profiles_edited_record = query.first()

    if profiles_edited_record:
        for key, value in {
            "id": id,
            "name": name,
            "user_id": user_id,
            "active_theme": active_theme,
            "created_at_dt": created_at_dt,
            "updated_at_dt": updated_at_dt,
            "emotional_mode": emotional_mode,
            "location_coords": location_coords,
            "preferred_language": preferred_language,
        }.items():
            setattr(profiles_edited_record, key, value)

        db.commit()

        db.refresh(profiles_edited_record)

        profiles_edited_record = (
            profiles_edited_record.to_dict()
            if hasattr(profiles_edited_record, "to_dict")
            else vars(profiles_edited_record)
        )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"profiles_edited_record": profiles_edited_record},
    }
    return res


async def delete_profiles_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.Profiles)
    query = query.filter(and_(models.Profiles.id == id))

    record_to_delete = query.first()
    if record_to_delete:
        db.delete(record_to_delete)
        db.commit()
        profiles_deleted = record_to_delete.to_dict()
    else:
        profiles_deleted = record_to_delete

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"profiles_deleted": profiles_deleted},
    }
    return res


async def post_platform_auth_package_mayson_auth_user_login(
    request: Request,
    db: Session,
    raw_data: schemas.PostPlatformAuthPackageMaysonAuthUserLogin,
):
    email: str = raw_data.email
    password: str = raw_data.password

    query = db.query(models.Users)
    query = query.filter(and_(models.Users.email == email))

    oneRecord = query.first()

    oneRecord = (
        (oneRecord.to_dict() if hasattr(oneRecord, "to_dict") else vars(oneRecord))
        if oneRecord
        else oneRecord
    )

    if oneRecord:
        from passlib.hash import md5_crypt

        password_hash_mayson = oneRecord["password"]
        password_valid = md5_crypt.verify(password, password_hash_mayson)
        if password_valid:
            validated_password = True
        else:
            validated_password = False
    else:
        validated_password = False

    login_status: str = "Login initiated"

    if validated_password:

        login_status = "Login success"

    else:

        raise HTTPException(status_code=401, detail="Bad credentials.")

    query = db.query(models.Users)
    query = query.filter(and_(models.Users.email == email))

    user_record = query.first()

    user_record = (
        (
            user_record.to_dict()
            if hasattr(user_record, "to_dict")
            else vars(user_record)
        )
        if user_record
        else user_record
    )

    import jwt
    from datetime import timezone

    secret_key = """D9Aaf3uA48mxl7u-bykvQDlnRMO8srrJ-YNMi7tLp2A="""
    bs_jwt_payload = {
        "exp": int(datetime.now(timezone.utc).timestamp() + 86400),
        "data": user_record,
    }

    generated_jwt = jwt.encode(bs_jwt_payload, secret_key, algorithm="HS256")

    login_status = "Login successful"

    res = {
        "status": 200,
        "message": "Login successful",
        "data": {"jwt": generated_jwt, "login_status": login_status},
    }
    return res


async def get_platform_auth_package_mayson_sso_auth_callback(
    request: Request,
    db: Session,
):

    user_identity: str = "i"

    user_password: str = "top_secret_area_51"

    from passlib.hash import md5_crypt

    encrypt_pass = md5_crypt.hash(user_password)

    # get user email from request

    try:
        param_obj = dict(request.query_params)

        not_found_page = "https://mayson.dev/not-found"
        user_identity = param_obj.get(
            "user_email", "no-user-identity-received-from-backend"
        )
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(500, str(e))

    query = db.query(models.Users)
    query = query.filter(and_(models.Users.email == user_identity))
    has_a_record = query.count() > 0

    if has_a_record:
        pass

    else:

        record_to_be_added = {"email": user_identity, "password": encrypt_pass}
        new_users = models.Users(**record_to_be_added)
        db.add(new_users)
        db.commit()
        db.refresh(new_users)
        post_user_record = new_users.to_dict()

    query = db.query(models.Users)
    query = query.filter(and_(models.Users.email == user_identity))

    user_record = query.first()

    user_record = (
        (
            user_record.to_dict()
            if hasattr(user_record, "to_dict")
            else vars(user_record)
        )
        if user_record
        else user_record
    )

    import jwt
    from datetime import timezone

    secret_key = """D9Aaf3uA48mxl7u-bykvQDlnRMO8srrJ-YNMi7tLp2A="""
    bs_jwt_payload = {
        "exp": int(datetime.now(timezone.utc).timestamp() + 86400),
        "data": user_record,
    }

    generated_jwt = jwt.encode(bs_jwt_payload, secret_key, algorithm="HS256")

    # define client

    try:
        request_token = generated_jwt or "no-generated-jwt"
        request_provider = param_obj.get("provider", "no-provider-from-backend")
        final_url = f'{param_obj.get("frontend-redirect", not_found_page)}?token={request_token}&provider={request_provider}'

        return RedirectResponse(url=final_url)
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(500, str(e))

    res = {
        "status": 200,
        "message": "The request has been successfully processed",
        "data": {"message": "success_response"},
    }
    return res


async def get_prayer_timings(
    request: Request,
    db: Session,
):

    query = db.query(models.PrayerTimings)

    prayer_timings_all = query.all()
    prayer_timings_all = (
        [new_data.to_dict() for new_data in prayer_timings_all]
        if prayer_timings_all
        else prayer_timings_all
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"prayer_timings_all": prayer_timings_all},
    }
    return res


async def get_health_logs(
    request: Request,
    db: Session,
):

    query = db.query(models.HealthLogs)

    health_logs_all = query.all()
    health_logs_all = (
        [new_data.to_dict() for new_data in health_logs_all]
        if health_logs_all
        else health_logs_all
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"health_logs_all": health_logs_all},
    }
    return res


async def get_health_logs_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.HealthLogs)
    query = query.filter(and_(models.HealthLogs.id == id))

    health_logs_one = query.first()

    health_logs_one = (
        (
            health_logs_one.to_dict()
            if hasattr(health_logs_one, "to_dict")
            else vars(health_logs_one)
        )
        if health_logs_one
        else health_logs_one
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"health_logs_one": health_logs_one},
    }
    return res


async def post_health_logs(
    request: Request,
    db: Session,
    raw_data: schemas.PostHealthLogs,
):
    user_id: Union[int, float] = raw_data.user_id
    log_date_dt: str = convert_to_datetime(raw_data.log_date_dt)
    sleep_hours: float = raw_data.sleep_hours
    heart_rate: Union[int, float] = raw_data.heart_rate
    blood_pressure_sys: Union[int, float] = raw_data.blood_pressure_sys
    blood_pressure_dia: Union[int, float] = raw_data.blood_pressure_dia
    blood_sugar: float = raw_data.blood_sugar
    body_temp: float = raw_data.body_temp
    respiratory_rate: Union[int, float] = raw_data.respiratory_rate
    water_ml: Union[int, float] = raw_data.water_ml
    calories_consumed: Union[int, float] = raw_data.calories_consumed
    steps_count: Union[int, float] = raw_data.steps_count
    notes: str = raw_data.notes
    created_at_dt: str = convert_to_datetime(raw_data.created_at_dt)

    record_to_be_added = {
        "notes": notes,
        "user_id": user_id,
        "water_ml": water_ml,
        "body_temp": body_temp,
        "heart_rate": heart_rate,
        "blood_sugar": blood_sugar,
        "log_date_dt": log_date_dt,
        "sleep_hours": sleep_hours,
        "steps_count": steps_count,
        "created_at_dt": created_at_dt,
        "respiratory_rate": respiratory_rate,
        "calories_consumed": calories_consumed,
        "blood_pressure_dia": blood_pressure_dia,
        "blood_pressure_sys": blood_pressure_sys,
    }
    new_health_logs = models.HealthLogs(**record_to_be_added)
    db.add(new_health_logs)
    db.commit()
    db.refresh(new_health_logs)
    health_logs_inserted_record = new_health_logs.to_dict()

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"health_logs_inserted_record": health_logs_inserted_record},
    }
    return res


async def get_prayer_timings_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.PrayerTimings)
    query = query.filter(and_(models.PrayerTimings.id == id))

    prayer_timings_one = query.first()

    prayer_timings_one = (
        (
            prayer_timings_one.to_dict()
            if hasattr(prayer_timings_one, "to_dict")
            else vars(prayer_timings_one)
        )
        if prayer_timings_one
        else prayer_timings_one
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"prayer_timings_one": prayer_timings_one},
    }
    return res


async def get_routine_steps_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.RoutineSteps)
    query = query.filter(and_(models.RoutineSteps.id == id))

    routine_steps_one = query.first()

    routine_steps_one = (
        (
            routine_steps_one.to_dict()
            if hasattr(routine_steps_one, "to_dict")
            else vars(routine_steps_one)
        )
        if routine_steps_one
        else routine_steps_one
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"routine_steps_one": routine_steps_one},
    }
    return res


async def post_routine_steps(
    request: Request,
    db: Session,
    raw_data: schemas.PostRoutineSteps,
):
    routine_id: Union[int, float] = raw_data.routine_id
    step_order: Union[int, float] = raw_data.step_order
    step_title: str = raw_data.step_title
    step_description: str = raw_data.step_description
    duration_minutes: Union[int, float] = raw_data.duration_minutes
    created_at_dt: str = convert_to_datetime(raw_data.created_at_dt)

    record_to_be_added = {
        "routine_id": routine_id,
        "step_order": step_order,
        "step_title": step_title,
        "created_at_dt": created_at_dt,
        "duration_minutes": duration_minutes,
        "step_description": step_description,
    }
    new_routine_steps = models.RoutineSteps(**record_to_be_added)
    db.add(new_routine_steps)
    db.commit()
    db.refresh(new_routine_steps)
    routine_steps_inserted_record = new_routine_steps.to_dict()

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"routine_steps_inserted_record": routine_steps_inserted_record},
    }
    return res


async def put_routine_steps_id(
    request: Request,
    db: Session,
    raw_data: schemas.PutRoutineStepsId,
):
    id: str = raw_data.id
    routine_id: Union[int, float] = raw_data.routine_id
    step_order: Union[int, float] = raw_data.step_order
    step_title: str = raw_data.step_title
    step_description: str = raw_data.step_description
    duration_minutes: Union[int, float] = raw_data.duration_minutes
    created_at_dt: str = convert_to_datetime(raw_data.created_at_dt)

    query = db.query(models.RoutineSteps)
    query = query.filter(and_(models.RoutineSteps.id == id))
    routine_steps_edited_record = query.first()

    if routine_steps_edited_record:
        for key, value in {
            "id": id,
            "routine_id": routine_id,
            "step_order": step_order,
            "step_title": step_title,
            "created_at_dt": created_at_dt,
            "duration_minutes": duration_minutes,
            "step_description": step_description,
        }.items():
            setattr(routine_steps_edited_record, key, value)

        db.commit()

        db.refresh(routine_steps_edited_record)

        routine_steps_edited_record = (
            routine_steps_edited_record.to_dict()
            if hasattr(routine_steps_edited_record, "to_dict")
            else vars(routine_steps_edited_record)
        )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"routine_steps_edited_record": routine_steps_edited_record},
    }
    return res


async def post_prayer_timings(
    request: Request,
    db: Session,
    raw_data: schemas.PostPrayerTimings,
):
    user_id: Union[int, float] = raw_data.user_id
    prayer_date: str = convert_to_datetime(raw_data.prayer_date)
    location_coords: str = raw_data.location_coords
    calculation_method: str = raw_data.calculation_method
    fajr_time: str = convert_to_datetime(raw_data.fajr_time)
    sunrise_time: str = convert_to_datetime(raw_data.sunrise_time)
    dhuhr_time: str = convert_to_datetime(raw_data.dhuhr_time)
    asr_time: str = convert_to_datetime(raw_data.asr_time)
    maghrib_time: str = convert_to_datetime(raw_data.maghrib_time)
    isha_time: str = convert_to_datetime(raw_data.isha_time)
    qibla_direction: float = raw_data.qibla_direction
    created_at_dt: str = convert_to_datetime(raw_data.created_at_dt)

    record_to_be_added = {
        "user_id": user_id,
        "asr_time": asr_time,
        "fajr_time": fajr_time,
        "isha_time": isha_time,
        "dhuhr_time": dhuhr_time,
        "prayer_date": prayer_date,
        "maghrib_time": maghrib_time,
        "sunrise_time": sunrise_time,
        "created_at_dt": created_at_dt,
        "location_coords": location_coords,
        "qibla_direction": qibla_direction,
        "calculation_method": calculation_method,
    }
    new_prayer_timings = models.PrayerTimings(**record_to_be_added)
    db.add(new_prayer_timings)
    db.commit()
    db.refresh(new_prayer_timings)
    prayer_timings_inserted_record = new_prayer_timings.to_dict()

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"prayer_timings_inserted_record": prayer_timings_inserted_record},
    }
    return res


async def put_users_id(
    request: Request,
    db: Session,
    raw_data: schemas.PutUsersId,
):
    id: str = raw_data.id
    email: str = raw_data.email
    password: str = raw_data.password
    created_at_dt: str = convert_to_datetime(raw_data.created_at_dt)

    query = db.query(models.Users)
    query = query.filter(and_(models.Users.id == id))
    users_edited_record = query.first()

    if users_edited_record:
        for key, value in {
            "id": id,
            "email": email,
            "password": password,
            "created_at_dt": created_at_dt,
        }.items():
            setattr(users_edited_record, key, value)

        db.commit()

        db.refresh(users_edited_record)

        users_edited_record = (
            users_edited_record.to_dict()
            if hasattr(users_edited_record, "to_dict")
            else vars(users_edited_record)
        )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"users_edited_record": users_edited_record},
    }
    return res


async def put_prayer_timings_id(
    request: Request,
    db: Session,
    raw_data: schemas.PutPrayerTimingsId,
):
    id: str = raw_data.id
    user_id: Union[int, float] = raw_data.user_id
    prayer_date: str = convert_to_datetime(raw_data.prayer_date)
    location_coords: str = raw_data.location_coords
    calculation_method: str = raw_data.calculation_method
    fajr_time: str = convert_to_datetime(raw_data.fajr_time)
    sunrise_time: str = convert_to_datetime(raw_data.sunrise_time)
    dhuhr_time: str = convert_to_datetime(raw_data.dhuhr_time)
    asr_time: str = convert_to_datetime(raw_data.asr_time)
    maghrib_time: str = convert_to_datetime(raw_data.maghrib_time)
    isha_time: str = convert_to_datetime(raw_data.isha_time)
    qibla_direction: float = raw_data.qibla_direction
    created_at_dt: str = convert_to_datetime(raw_data.created_at_dt)

    query = db.query(models.PrayerTimings)
    query = query.filter(and_(models.PrayerTimings.id == id))
    prayer_timings_edited_record = query.first()

    if prayer_timings_edited_record:
        for key, value in {
            "id": id,
            "user_id": user_id,
            "asr_time": asr_time,
            "fajr_time": fajr_time,
            "isha_time": isha_time,
            "dhuhr_time": dhuhr_time,
            "prayer_date": prayer_date,
            "maghrib_time": maghrib_time,
            "sunrise_time": sunrise_time,
            "created_at_dt": created_at_dt,
            "location_coords": location_coords,
            "qibla_direction": qibla_direction,
            "calculation_method": calculation_method,
        }.items():
            setattr(prayer_timings_edited_record, key, value)

        db.commit()

        db.refresh(prayer_timings_edited_record)

        prayer_timings_edited_record = (
            prayer_timings_edited_record.to_dict()
            if hasattr(prayer_timings_edited_record, "to_dict")
            else vars(prayer_timings_edited_record)
        )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"prayer_timings_edited_record": prayer_timings_edited_record},
    }
    return res


async def delete_prayer_timings_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.PrayerTimings)
    query = query.filter(and_(models.PrayerTimings.id == id))

    record_to_delete = query.first()
    if record_to_delete:
        db.delete(record_to_delete)
        db.commit()
        prayer_timings_deleted = record_to_delete.to_dict()
    else:
        prayer_timings_deleted = record_to_delete

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"prayer_timings_deleted": prayer_timings_deleted},
    }
    return res


async def put_health_logs_id(
    request: Request,
    db: Session,
    raw_data: schemas.PutHealthLogsId,
):
    id: str = raw_data.id
    user_id: Union[int, float] = raw_data.user_id
    log_date_dt: str = convert_to_datetime(raw_data.log_date_dt)
    sleep_hours: float = raw_data.sleep_hours
    heart_rate: Union[int, float] = raw_data.heart_rate
    blood_pressure_sys: Union[int, float] = raw_data.blood_pressure_sys
    blood_pressure_dia: Union[int, float] = raw_data.blood_pressure_dia
    blood_sugar: float = raw_data.blood_sugar
    body_temp: float = raw_data.body_temp
    respiratory_rate: Union[int, float] = raw_data.respiratory_rate
    water_ml: Union[int, float] = raw_data.water_ml
    calories_consumed: Union[int, float] = raw_data.calories_consumed
    steps_count: Union[int, float] = raw_data.steps_count
    notes: str = raw_data.notes
    created_at_dt: str = convert_to_datetime(raw_data.created_at_dt)

    query = db.query(models.HealthLogs)
    query = query.filter(and_(models.HealthLogs.id == id))
    health_logs_edited_record = query.first()

    if health_logs_edited_record:
        for key, value in {
            "id": id,
            "notes": notes,
            "user_id": user_id,
            "water_ml": water_ml,
            "body_temp": body_temp,
            "heart_rate": heart_rate,
            "blood_sugar": blood_sugar,
            "log_date_dt": log_date_dt,
            "sleep_hours": sleep_hours,
            "steps_count": steps_count,
            "created_at_dt": created_at_dt,
            "respiratory_rate": respiratory_rate,
            "calories_consumed": calories_consumed,
            "blood_pressure_dia": blood_pressure_dia,
            "blood_pressure_sys": blood_pressure_sys,
        }.items():
            setattr(health_logs_edited_record, key, value)

        db.commit()

        db.refresh(health_logs_edited_record)

        health_logs_edited_record = (
            health_logs_edited_record.to_dict()
            if hasattr(health_logs_edited_record, "to_dict")
            else vars(health_logs_edited_record)
        )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"health_logs_edited_record": health_logs_edited_record},
    }
    return res


async def delete_users_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.Users)
    query = query.filter(and_(models.Users.id == id))

    record_to_delete = query.first()
    if record_to_delete:
        db.delete(record_to_delete)
        db.commit()
        users_deleted = record_to_delete.to_dict()
    else:
        users_deleted = record_to_delete

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"users_deleted": users_deleted},
    }
    return res


async def get_platform_auth_package_mayson_sso_auth_me(
    request: Request,
    db: Session,
):

    # get auth header

    try:
        auth_header = request.headers.get("authorization")
        auth_header = (
            auth_header[7:]
            if auth_header and auth_header.lower().startswith("bearer ")
            else auth_header
        )
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(500, str(e))

    import jwt

    try:
        user_profile = jwt.decode(
            auth_header,
            """D9Aaf3uA48mxl7u-bykvQDlnRMO8srrJ-YNMi7tLp2A=""",
            algorithms=["HS256"],
        )
    except jwt.ExpiredSignatureError:
        raise HTTPException(status_code=401, detail="Token has expired.")
    except jwt.InvalidTokenError:
        raise HTTPException(status_code=401, detail="Invalid token.")

    # profile_data = user_profile["data"]

    try:
        profile_data = user_profile["data"]
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(500, str(e))

    res = {
        "status": 200,
        "message": "The request has been successfully processed",
        "data": {"user_profile": profile_data},
    }
    return res


async def delete_health_logs_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.HealthLogs)
    query = query.filter(and_(models.HealthLogs.id == id))

    record_to_delete = query.first()
    if record_to_delete:
        db.delete(record_to_delete)
        db.commit()
        health_logs_deleted = record_to_delete.to_dict()
    else:
        health_logs_deleted = record_to_delete

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"health_logs_deleted": health_logs_deleted},
    }
    return res


async def delete_routine_steps_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.RoutineSteps)
    query = query.filter(and_(models.RoutineSteps.id == id))

    record_to_delete = query.first()
    if record_to_delete:
        db.delete(record_to_delete)
        db.commit()
        routine_steps_deleted = record_to_delete.to_dict()
    else:
        routine_steps_deleted = record_to_delete

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"routine_steps_deleted": routine_steps_deleted},
    }
    return res


async def get_platform_auth_package_mayson_sso_auth_login_google(
    request: Request,
    db: Session,
):

    # define client

    try:
        import httpx

        async def google_login():
            async with httpx.AsyncClient() as client:
                headers = {
                    "Authorization": "Bearer v4.public.eyJlbWFpbF9pZCI6ICJoYWlkZXJyYXphMjU5QGdtYWlsLmNvbSIsICJ1c2VyX2lkIjogIjdiOWQzYTg4ZWNkMjQ3NjhhNmIyYTE1MjkwZmNkNDBkIiwgIm9yZ19pZCI6ICJOQSIsICJzdGF0ZSI6ICJzaWdudXAiLCAicm9sZV9uYW1lIjogIk5BIiwgInJvbGVfaWQiOiAiTkEiLCAicGxhbl9pZCI6ICIxMTQiLCAiYWNjb3VudF92ZXJpZmllZCI6ICIxIiwgImFjY291bnRfc3RhdHVzIjogIjAiLCAidXNlcl9uYW1lIjogIjdiOWQzYTg4ZWNkMjQ3NjhhNmIyYTE1MjkwZmNkNDBkIiwgInNpZ251cF9xdWVzdGlvbiI6IDAsICJ0b2tlbl9saW1pdCI6IG51bGwsICJ0b2tlbl90eXBlIjogImFjY2VzcyIsICJleHAiOiAxNzgyMjU4NTExLCAiZXhwaXJ5X3RpbWUiOiAxNzgyMjU4NTExfQXPI1txt-wTYTL4g6vWJo2U1wm9EGgKe_kaInohQgGXkZBeIcHONKrOHgqJaPkRUTFRZ-MvPJ83adDXKnu8mAE",
                    "Content-Type": "application/json",
                }

                res = await client.get(
                    "https://cc1fbde45ead-in-south-01.mayson.dev/sigma/api/v1/sso/auth/google/login?collection_id=coll_44bf5b7e3c754faa9ba6364ef847ff80",
                    headers=headers,
                )

            res.raise_for_status()

            try:
                response_obj = dict(res.json())
                final_url = response_obj.get("value")
                return final_url
            except Exception as e:
                return f"https://mayson.dev/not-found?reason={str(e)}"

        return RedirectResponse(url=await google_login())
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(500, str(e))

    res = {
        "status": 200,
        "message": "The request has been successfully processed",
        "data": {"message": "success_response"},
    }
    return res


async def post_platform_auth_package_mayson_auth_user_register(
    request: Request,
    db: Session,
    raw_data: schemas.PostPlatformAuthPackageMaysonAuthUserRegister,
):
    email: str = raw_data.email
    password: str = raw_data.password

    query = db.query(models.Users)
    query = query.filter(and_(models.Users.email == email))

    existing_record = query.first()

    existing_record = (
        (
            existing_record.to_dict()
            if hasattr(existing_record, "to_dict")
            else vars(existing_record)
        )
        if existing_record
        else existing_record
    )

    if existing_record:

        raise HTTPException(status_code=400, detail="User already exists.")
    else:
        pass

    from passlib.hash import md5_crypt

    encrypt_pass = md5_crypt.hash(password)

    record_to_be_added = {"email": email, "password": encrypt_pass}
    new_users = models.Users(**record_to_be_added)
    db.add(new_users)
    db.commit()
    db.refresh(new_users)
    post_user_record = new_users.to_dict()

    res = {"status": 200, "message": "User registered successfully", "data": {}}
    return res
