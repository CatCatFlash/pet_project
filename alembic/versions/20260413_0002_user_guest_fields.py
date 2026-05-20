"""增加游客身份字段

修订版本 ID: 20260413_0002
依赖版本: 20260411_0001
创建时间: 2026-04-13 10:00:00
"""

from typing import Sequence, Union

from alembic import op
import sqlalchemy as sa

# Alembic 使用的迁移标识。
revision: str = "20260413_0002"
down_revision: Union[str, None] = "20260411_0001"
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None


def upgrade() -> None:
    op.add_column(
        "user",
        sa.Column("user_type", sa.String(length=16), server_default=sa.text("'guest'"), nullable=False),
    )
    op.add_column("user", sa.Column("guest_id", sa.String(length=64), nullable=True))
    op.alter_column("user", "mobile", existing_type=sa.String(length=20), nullable=True)

    op.create_index(op.f("ix_user_user_type"), "user", ["user_type"], unique=False)
    op.create_index(op.f("ix_user_guest_id"), "user", ["guest_id"], unique=True)

    # 兼容已有存量用户：手机号用户补为 mobile，避免后续约束冲突。
    op.execute("UPDATE user SET user_type='mobile' WHERE mobile IS NOT NULL AND user_type='guest'")
    # 兜底处理：如果存在 guest 且 guest_id 为空，迁移期生成占位 guest_id。
    op.execute(
        "UPDATE user SET guest_id=CONCAT('migrated_guest_', id) "
        "WHERE user_type='guest' AND guest_id IS NULL"
    )

    op.create_check_constraint(
        "ck_user_guest_id_required_for_guest",
        "user",
        "(user_type <> 'guest') OR (guest_id IS NOT NULL)",
    )


def downgrade() -> None:
    op.drop_constraint("ck_user_guest_id_required_for_guest", "user", type_="check")
    op.drop_index(op.f("ix_user_guest_id"), table_name="user")
    op.drop_index(op.f("ix_user_user_type"), table_name="user")

    op.alter_column("user", "mobile", existing_type=sa.String(length=20), nullable=False)
    op.drop_column("user", "guest_id")
    op.drop_column("user", "user_type")
