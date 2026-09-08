"""Add numero_pro to projet table

Revision ID: 7de740e30f80
Revises: d61f1568f173
Create Date: 2025-12-12 16:58:31.440408

"""
from alembic import op
import sqlalchemy as sa


# revision identifiers, used by Alembic.
revision = '7de740e30f80'
down_revision = 'd61f1568f173'
branch_labels = None
depends_on = None


def upgrade():
    # Step 1: Add numero_pro column to projet (nullable first)
    with op.batch_alter_table('projet', schema=None) as batch_op:
        batch_op.add_column(sa.Column('numero_pro', sa.String(length=10), nullable=True))

    # Step 2: Populate existing data with P001, P002, etc.
    connection = op.get_bind()
    
    # Get all projects and populate numero_pro
    result = connection.execute(sa.text("SELECT id_pro FROM projet ORDER BY id_pro"))
    
    for row in result:
        id_pro = row[0]
        numero_pro = f"P{id_pro:03d}"
        connection.execute(
            sa.text("UPDATE projet SET numero_pro = :num WHERE id_pro = :id"),
            {"num": numero_pro, "id": id_pro}
        )
    
    # Step 3: Alter column to NOT NULL
    with op.batch_alter_table('projet', schema=None) as batch_op:
        batch_op.alter_column('numero_pro',
                   existing_type=sa.String(length=10),
                   nullable=False,
                   existing_nullable=True)
        # Add unique constraint
        batch_op.create_unique_constraint('uq_projet_numero_pro', ['numero_pro'])

    # ### end Alembic commands ###


def downgrade():
    # Step 1: Drop unique constraint and column from projet
    with op.batch_alter_table('projet', schema=None) as batch_op:
        batch_op.drop_constraint('uq_projet_numero_pro', type_='unique')
        batch_op.drop_column('numero_pro')

    # ### end Alembic commands ###