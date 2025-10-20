# User Deletion Fix - Database Cascade Issue

## Root Cause Found

Error: IntegrityError - null value in column user_id violates not-null constraint

Problem: When deleting a user, SQLAlchemy was trying to SET user_id to NULL instead of DELETING related records.

## The Fix

File: app/models/user.py

Before:
user_organizations = relationship("UserOrganization", back_populates="user")

After:
user_organizations = relationship("UserOrganization", back_populates="user", cascade="all, delete-orphan")

## What Changed

Before (WRONG):
DELETE user -> UPDATE user_organizations SET user_id=NULL -> ERROR

After (CORRECT):
DELETE user -> DELETE FROM user_organizations -> SUCCESS

## Testing

1. Login as Super Admin
2. Go to User Management
3. Click Delete on any user
4. Should delete successfully

## Safety Checks

- Cannot delete yourself
- Cannot delete super admins
- User must exist

Backend restarted with fix applied.
