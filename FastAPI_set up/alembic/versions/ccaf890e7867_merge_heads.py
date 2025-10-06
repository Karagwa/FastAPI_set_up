"""Merge heads

Revision ID: ccaf890e7867
Revises: 356ce2f31f2e, 3e5b2272daf5
Create Date: 2025-09-17 13:36:46.110805

"""
from typing import Sequence, Union

from alembic import op
import sqlalchemy as sa


# revision identifiers, used by Alembic.
revision: str = 'ccaf890e7867'
down_revision: Union[str, None] = ('356ce2f31f2e', '3e5b2272daf5')
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None


def upgrade() -> None:
    pass


def downgrade() -> None:
    pass
