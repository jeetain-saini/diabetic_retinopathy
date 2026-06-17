"""Role-Based Access Control: roles, permissions, and their mapping."""

from __future__ import annotations

from enum import Enum


class Role(str, Enum):
    ADMIN = "admin"
    DOCTOR = "doctor"
    TECHNICIAN = "technician"


class Permission(str, Enum):
    MANAGE_USERS = "manage_users"
    MANAGE_PATIENTS = "manage_patients"      # update/delete
    CREATE_PATIENTS = "create_patients"
    VIEW_PATIENTS = "view_patients"
    VIEW_LIMITED_PATIENTS = "view_limited_patients"
    MANAGE_SCANS = "manage_scans"
    UPLOAD_SCANS = "upload_scans"
    VIEW_SCANS = "view_scans"
    VIEW_ASSIGNED_SCANS = "view_assigned_scans"
    MANAGE_REPORTS = "manage_reports"
    VIEW_REPORTS = "view_reports"
    REVIEW_REPORTS = "review_reports"      # approve/reject/request-revision/sign
    DOWNLOAD_REPORTS = "download_reports"
    VIEW_ANALYTICS = "view_analytics"
    SYSTEM_SETTINGS = "system_settings"


ROLE_PERMISSIONS: dict[Role, set[Permission]] = {
    Role.ADMIN: set(Permission),  # admin has every permission
    Role.DOCTOR: {
        Permission.VIEW_PATIENTS,
        Permission.CREATE_PATIENTS,
        Permission.UPLOAD_SCANS,
        Permission.VIEW_SCANS,
        Permission.VIEW_REPORTS,
        Permission.DOWNLOAD_REPORTS,
        Permission.VIEW_ANALYTICS,
    },
    Role.TECHNICIAN: {
        Permission.UPLOAD_SCANS,
        Permission.VIEW_ASSIGNED_SCANS,
        Permission.VIEW_LIMITED_PATIENTS,
    },
}


def permissions_for(role: str) -> set[Permission]:
    try:
        return ROLE_PERMISSIONS.get(Role(role), set())
    except ValueError:
        return set()


def has_permission(role: str, permission: Permission) -> bool:
    return permission in permissions_for(role)
