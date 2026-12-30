"""Everything in Superset that is not a dashboard. Safe to run again.

  Demo warehouse   the read-only connection
  monthly_kpis     governed dataset, with saved metrics
  daily_revenue    governed dataset, with saved metrics
  line_facts       governed dataset, one row per order line, for drill-down
  Demo viewer      a role that can view the datasets and the rows behind a chart
  EMEA only        a row-level security rule: region = 'EMEA'
  emea             a user with both roles, password emea-viewer-1

The connection and datasets have fixed UUIDs. A dashboard export refers to
them by UUID, so an export committed on one machine imports on another.
"""

import os
import uuid

from superset.app import create_app

NAMESPACE = uuid.UUID("6f1d3f5e-6d0b-4b52-9a57-0d8f4c1b2a10")

REVENUE = ("revenue", "Revenue", "SUM(revenue)", "$,.3s", "Completed orders, net of discounts")
ORDERS = ("orders", "Orders", "SUM(orders)", ",d", "Completed orders")
DATASETS = {
    "monthly_kpis": (
        "month",
        "Monthly revenue against target, by region.",
        [
            REVENUE,
            ("target", "Target", "SUM(revenue_target)", "$,.3s", "Monthly plan"),
            (
                "attainment",
                "Attainment",
                "SUM(revenue) / NULLIF(SUM(revenue_target), 0)",
                ".1%",
                "Revenue divided by target",
            ),
            ORDERS,
        ],
    ),
    "daily_revenue": (
        "order_date",
        "Daily revenue by region, segment and channel.",
        [REVENUE, ORDERS],
    ),
    "line_facts": (
        "order_date",
        "One row per order line, with product and category. For drilling down.",
        [
            REVENUE,
            ("orders", "Orders", "COUNT(DISTINCT order_id)", ",d", "Completed orders"),
            ("units", "Units", "SUM(units)", ",d", "Units sold"),
        ],
    ),
}
# Calculated columns, by dataset: name, label, SQL, description.
COLUMNS = {
    "line_facts": [
        ("quarter", "Quarter", """to_char(order_date, '"Q"Q YYYY')""", "Calendar quarter, such as Q3 2026"),
    ],
}

app = create_app()

with app.app_context():
    from superset.connectors.sqla.models import RowLevelSecurityFilter, SqlaTable, SqlMetric, TableColumn
    from superset.extensions import db
    from superset.extensions import security_manager as sm
    from superset.models.core import Database

    session = db.session

    database = session.query(Database).filter_by(database_name="Demo warehouse").one_or_none()
    if database is None:
        database = Database(database_name="Demo warehouse", expose_in_sqllab=True)
        database.uuid = uuid.uuid5(NAMESPACE, "database")
        database.set_sqlalchemy_uri(os.environ["WAREHOUSE_RO_URL"])
        session.add(database)
        session.commit()

    datasets = []
    for name, (time_column, description, metrics) in DATASETS.items():
        table = session.query(SqlaTable).filter_by(schema="metrics", table_name=name).one_or_none()
        if table is None:
            table = SqlaTable(table_name=name, schema="metrics", database=database)
            table.uuid = uuid.uuid5(NAMESPACE, name)
            session.add(table)
            session.commit()
            table.fetch_metadata()
        table.main_dttm_col = time_column
        table.description = description
        table.metrics = (
            [
                SqlMetric(
                    uuid=uuid.uuid5(NAMESPACE, f"{name}.{key}"),
                    metric_name=key,
                    verbose_name=label,
                    expression=sql,
                    d3format=fmt,
                    description=text,
                )
                for key, label, sql, fmt, text in metrics
            ]
            if {m.metric_name for m in table.metrics} != {m[0] for m in metrics}
            else table.metrics
        )
        for key, label, sql, text in COLUMNS.get(name, []):
            if key not in {c.column_name for c in table.columns}:
                table.columns.append(
                    TableColumn(
                        uuid=uuid.uuid5(NAMESPACE, f"{name}.column.{key}"),
                        column_name=key,
                        verbose_name=label,
                        expression=sql,
                        description=text,
                        type="TEXT",
                        groupby=True,
                        filterable=True,
                    )
                )
        session.commit()
        datasets.append(table)

    viewer = sm.find_role("Demo viewer") or sm.add_role("Demo viewer")
    grants = list(sm.find_role("Gamma").permissions)
    grants += [sm.add_permission_view_menu("datasource_access", d.get_perm()) for d in datasets]
    # Lets a viewer right-click a chart and see its rows. The EMEA rule still applies.
    grants.append(sm.add_permission_view_menu("can_samples", "Datasource"))
    for grant in grants:
        if grant not in viewer.permissions:
            viewer.permissions.append(grant)

    emea_role = sm.find_role("EMEA only") or sm.add_role("EMEA only")
    rule = session.query(RowLevelSecurityFilter).filter_by(name="EMEA only").one_or_none()
    if rule is None:
        rule = RowLevelSecurityFilter(name="EMEA only", filter_type="Regular", clause="region = 'EMEA'")
        session.add(rule)
    rule.tables = datasets
    rule.roles = [emea_role]

    if sm.find_user(username="emea") is None:
        sm.add_user(
            "emea", "EMEA", "Viewer", "emea@demo.local", [viewer, emea_role], password="emea-viewer-1"
        )
    session.commit()
    print(f"[superset-setup] ready: {', '.join(DATASETS)}, EMEA only rule, user emea")
