"""Add latitude and longitude to itinerary

Revision ID: e23967885534
Revises: None
Create Date: 2025-04-18 21:55:31.572312

"""
from typing import Sequence, Union

from alembic import op
import sqlalchemy as sa


# revision identifiers, used by Alembic.
revision: str = 'e23967885534'
down_revision: Union[str, None] = None
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None


def upgrade():
    op.add_column('itinerary', sa.Column('latitude', sa.Float()))
    op.add_column('itinerary', sa.Column('longitude', sa.Float()))


def downgrade():
    op.drop_column('itinerary', 'longitude')
    op.drop_column('itinerary', 'latitude')