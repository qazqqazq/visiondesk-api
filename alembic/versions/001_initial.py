"""initial

Revision ID: 001
"""

from typing import Sequence, Union

import sqlalchemy as sa
from alembic import op

revision: str = "001"
down_revision: Union[str, None] = None


def upgrade() -> None:
    op.create_table(
        "licenses",
        sa.Column("id", sa.Integer(), primary_key=True),
        sa.Column("key_hash", sa.String(64), nullable=False, unique=True),
        sa.Column("plan", sa.String(32), nullable=False),
        sa.Column("max_devices", sa.Integer(), nullable=False),
        sa.Column("expires_at", sa.DateTime(timezone=True)),
        sa.Column("created_at", sa.DateTime(timezone=True), server_default=sa.text("now()")),
    )
    op.create_table(
        "devices",
        sa.Column("id", sa.Integer(), primary_key=True),
        sa.Column("fingerprint_hash", sa.String(64), nullable=False, unique=True),
        sa.Column("token", sa.String(64), nullable=False, unique=True),
        sa.Column("label", sa.String(128)),
        sa.Column("license_id", sa.Integer(), sa.ForeignKey("licenses.id")),
        sa.Column("is_active", sa.Boolean(), nullable=False),
        sa.Column("created_at", sa.DateTime(timezone=True), server_default=sa.text("now()")),
    )
    op.create_index("ix_devices_fingerprint", "devices", ["fingerprint_hash"], unique=True)
    op.create_table(
        "inference_jobs",
        sa.Column("id", sa.Integer(), primary_key=True),
        sa.Column("device_id", sa.Integer(), sa.ForeignKey("devices.id"), nullable=False),
        sa.Column("status", sa.Enum("queued", "processing", "done", "failed", name="job_status"), nullable=False),
        sa.Column("source_name", sa.String(255)),
        sa.Column("result_json", sa.Text()),
        sa.Column("latency_ms", sa.Integer()),
        sa.Column("error", sa.String(512)),
        sa.Column("created_at", sa.DateTime(timezone=True), server_default=sa.text("now()")),
        sa.Column("completed_at", sa.DateTime(timezone=True)),
    )
    op.create_index("ix_jobs_device", "inference_jobs", ["device_id"])
    op.create_index("ix_jobs_status", "inference_jobs", ["status"])


def downgrade() -> None:
    op.drop_table("inference_jobs")
    op.drop_table("devices")
    op.drop_table("licenses")
    op.execute("DROP TYPE IF EXISTS job_status")
