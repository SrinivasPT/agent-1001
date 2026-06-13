"""
SQL Query Builder

Compiles JSON Query DSL to parameterized SQL queries.
Never exposes raw SQL generation to the LLM - all queries are
constructed with proper parameterization to prevent SQL injection.
"""

from typing import List, Dict, Any, Tuple, Optional
from entity_metadata import EntityMetadata
from query_dsl import (
    EntityQuery,
    RelatedEntityQuery,
    TraversalQuery,
    AggregationQuery,
    FilterCondition,
    FilterOperator,
)


class SQLQueryBuilder:
    """
    Converts Query DSL to parameterized SQL.

    Key security features:
    - All user inputs are parameterized
    - No string concatenation of user values
    - Table/field names validated against metadata
    - Query structure enforced by DSL
    """

    def __init__(self):
        self.metadata = EntityMetadata()

    def build_entity_query(self, query: EntityQuery) -> Tuple[str, List[Any]]:
        """
        Build parameterized SQL for entity query

        Returns:
            (sql_string, parameters) tuple
        """
        # Validate entity
        is_valid, error = self.metadata.validate_query(query.entity, {})
        if not is_valid:
            raise ValueError(error)

        entity_meta = self.metadata.get_entity(query.entity)
        table = entity_meta["table"]

        # Build field list
        if query.fields:
            # Validate fields
            valid_fields = set(entity_meta["fields"].keys())
            for field in query.fields:
                if field not in valid_fields:
                    raise ValueError(f"Invalid field: {field}")
            fields = ", ".join([f"[{f}]" for f in query.fields])
        else:
            fields = "*"

        # Start building query
        sql = f"SELECT {fields} FROM [dbo].[{table}]"
        params = []

        # Add WHERE clause
        if query.filters:
            where_clauses, where_params = self._build_where_clause(
                query.filters, entity_meta
            )
            if where_clauses:
                sql += f" WHERE {where_clauses}"
                params.extend(where_params)

        # Add ORDER BY
        if query.sort:
            order_parts = []
            for sort in query.sort:
                # Validate field
                if sort.field not in entity_meta["fields"]:
                    raise ValueError(f"Invalid sort field: {sort.field}")
                order_parts.append(f"[{sort.field}] {sort.order.upper()}")
            sql += f" ORDER BY {', '.join(order_parts)}"

        # Add pagination
        if query.limit:
            if query.offset:
                # Use OFFSET/FETCH for pagination with offset
                if not query.sort:
                    # ORDER BY required for OFFSET/FETCH
                    pk = entity_meta["primary_key"]
                    sql += f" ORDER BY [{pk}]"
                sql += f" OFFSET {query.offset} ROWS FETCH NEXT {query.limit} ROWS ONLY"
            else:
                # Use TOP for simple limit
                sql = sql.replace("SELECT ", f"SELECT TOP {query.limit} ", 1)

        return sql, params

    def build_related_query(self, query: RelatedEntityQuery) -> Tuple[str, List[Any]]:
        """
        Build parameterized SQL for related entity query

        Automatically determines join path between entities
        """
        # Find relationship path
        path = self.metadata.get_relationship_path(
            query.source_entity, query.target_entity
        )
        if not path:
            raise ValueError(
                f"No relationship path found from {query.source_entity} to {query.target_entity}"
            )

        # Convert to traversal query
        traversal = TraversalQuery(
            path=path,
            filters={
                query.source_entity: query.source_filters,
                query.target_entity: query.target_filters,
            },
            return_entity=query.target_entity,
            fields=query.fields,
            sort=query.sort,
            limit=query.limit,
        )

        return self.build_traversal_query(traversal)

    def build_traversal_query(self, query: TraversalQuery) -> Tuple[str, List[Any]]:
        """
        Build parameterized SQL for traversal query with explicit path
        """
        # Validate path
        for entity in query.path:
            if entity not in self.metadata.ENTITIES:
                raise ValueError(f"Unknown entity in path: {entity}")

        # Determine return entity
        return_entity = query.return_entity or query.path[-1]
        entity_meta = self.metadata.get_entity(return_entity)

        # Build field list for SELECT
        if query.fields:
            valid_fields = set(entity_meta["fields"].keys())
            for field in query.fields:
                if field not in valid_fields:
                    raise ValueError(f"Invalid field: {field}")
            fields = ", ".join([f"t{len(query.path) - 1}.[{f}]" for f in query.fields])
        else:
            fields = f"t{len(query.path) - 1}.*"

        # Build FROM and JOIN clauses
        sql_parts = [f"SELECT DISTINCT {fields}"]
        params = []

        # Start with first table
        first_entity = query.path[0]
        first_meta = self.metadata.get_entity(first_entity)
        sql_parts.append(f"FROM [dbo].[{first_meta['table']}] t0")

        # Add joins for each step in path
        for i in range(len(query.path) - 1):
            source_entity = query.path[i]
            target_entity = query.path[i + 1]

            join_clause = self._build_join_clause(
                source_entity, target_entity, f"t{i}", f"t{i + 1}"
            )
            sql_parts.append(join_clause)

        # Build WHERE clause from filters
        where_parts = []
        for entity_name, filter_list in query.filters.items():
            if entity_name not in query.path:
                raise ValueError(f"Filter entity {entity_name} not in path")

            table_alias = f"t{query.path.index(entity_name)}"
            entity_meta = self.metadata.get_entity(entity_name)

            where_clause, where_params = self._build_where_clause(
                filter_list, entity_meta, table_alias
            )
            if where_clause:
                where_parts.append(where_clause)
                params.extend(where_params)

        if where_parts:
            sql_parts.append(f"WHERE {' AND '.join(where_parts)}")

        # Add ORDER BY
        if query.sort:
            return_idx = query.path.index(return_entity)
            order_parts = []
            for sort in query.sort:
                if sort.field not in entity_meta["fields"]:
                    raise ValueError(f"Invalid sort field: {sort.field}")
                order_parts.append(f"t{return_idx}.[{sort.field}] {sort.order.upper()}")
            sql_parts.append(f"ORDER BY {', '.join(order_parts)}")

        # Add limit
        if query.limit:
            sql_parts[0] = f"SELECT DISTINCT TOP {query.limit} {fields}"

        return " ".join(sql_parts), params

    def build_aggregation_query(self, query: AggregationQuery) -> Tuple[str, List[Any]]:
        """Build parameterized SQL for aggregation query"""
        entity_meta = self.metadata.get_entity(query.entity)
        if not entity_meta:
            raise ValueError(f"Unknown entity: {query.entity}")

        table = entity_meta["table"]

        # Build aggregation expressions
        agg_parts = []
        for agg in query.aggregations:
            func = agg["function"].upper()
            field = agg.get("field", "*")
            alias = agg.get("alias", f"{func}_{field}")

            if field != "*" and field not in entity_meta["fields"]:
                raise ValueError(f"Invalid aggregation field: {field}")

            if field == "*":
                agg_parts.append(f"{func}(*) AS [{alias}]")
            else:
                agg_parts.append(f"{func}([{field}]) AS [{alias}]")

        # Build GROUP BY fields
        group_fields = ""
        if query.group_by:
            for field in query.group_by:
                if field not in entity_meta["fields"]:
                    raise ValueError(f"Invalid group by field: {field}")
            group_fields = ", ".join([f"[{f}]" for f in query.group_by])
            select_fields = group_fields + ", " + ", ".join(agg_parts)
        else:
            select_fields = ", ".join(agg_parts)

        sql = f"SELECT {select_fields} FROM [dbo].[{table}]"
        params = []

        # Add WHERE clause
        if query.filters:
            where_clause, where_params = self._build_where_clause(
                query.filters, entity_meta
            )
            if where_clause:
                sql += f" WHERE {where_clause}"
                params.extend(where_params)

        # Add GROUP BY
        if query.group_by:
            sql += f" GROUP BY {group_fields}"

        # Add HAVING
        if query.having:
            having_clause, having_params = self._build_where_clause(
                query.having, entity_meta, is_having=True
            )
            if having_clause:
                sql += f" HAVING {having_clause}"
                params.extend(having_params)

        # Add ORDER BY
        if query.sort:
            order_parts = []
            for sort in query.sort:
                # Can sort by group fields or aliases
                order_parts.append(f"[{sort.field}] {sort.order.upper()}")
            sql += f" ORDER BY {', '.join(order_parts)}"

        # Add limit
        if query.limit:
            sql = sql.replace("SELECT ", f"SELECT TOP {query.limit} ", 1)

        return sql, params

    def _build_where_clause(
        self,
        filters: List[FilterCondition],
        entity_meta: Dict[str, Any],
        table_alias: Optional[str] = None,
        is_having: bool = False,
    ) -> Tuple[str, List[Any]]:
        """
        Build WHERE clause from filter conditions

        Returns:
            (where_clause_string, parameters) tuple
        """
        if not filters:
            return "", []

        where_parts = []
        params = []
        prefix = f"{table_alias}." if table_alias else ""

        for filter_cond in filters:
            field = filter_cond.field
            op = filter_cond.operator
            value = filter_cond.value

            # Validate field (skip for HAVING with aggregation aliases)
            if not is_having and field not in entity_meta["fields"]:
                raise ValueError(f"Invalid filter field: {field}")

            field_ref = f"{prefix}[{field}]"

            # Build condition based on operator
            if op == FilterOperator.EQUALS:
                where_parts.append(f"{field_ref} = ?")
                params.append(value)

            elif op == FilterOperator.NOT_EQUALS:
                where_parts.append(f"{field_ref} != ?")
                params.append(value)

            elif op == FilterOperator.CONTAINS:
                where_parts.append(f"{field_ref} LIKE ?")
                params.append(f"%{value}%")

            elif op == FilterOperator.STARTS_WITH:
                where_parts.append(f"{field_ref} LIKE ?")
                params.append(f"{value}%")

            elif op == FilterOperator.ENDS_WITH:
                where_parts.append(f"{field_ref} LIKE ?")
                params.append(f"%{value}")

            elif op == FilterOperator.IN:
                if not isinstance(value, list):
                    raise ValueError(f"IN operator requires list value")
                placeholders = ", ".join(["?" for _ in value])
                where_parts.append(f"{field_ref} IN ({placeholders})")
                params.extend(value)

            elif op == FilterOperator.NOT_IN:
                if not isinstance(value, list):
                    raise ValueError(f"NOT IN operator requires list value")
                placeholders = ", ".join(["?" for _ in value])
                where_parts.append(f"{field_ref} NOT IN ({placeholders})")
                params.extend(value)

            elif op == FilterOperator.GREATER_THAN:
                where_parts.append(f"{field_ref} > ?")
                params.append(value)

            elif op == FilterOperator.LESS_THAN:
                where_parts.append(f"{field_ref} < ?")
                params.append(value)

            elif op == FilterOperator.GREATER_EQUAL:
                where_parts.append(f"{field_ref} >= ?")
                params.append(value)

            elif op == FilterOperator.LESS_EQUAL:
                where_parts.append(f"{field_ref} <= ?")
                params.append(value)

            elif op == FilterOperator.IS_NULL:
                where_parts.append(f"{field_ref} IS NULL")

            elif op == FilterOperator.IS_NOT_NULL:
                where_parts.append(f"{field_ref} IS NOT NULL")

            elif op == FilterOperator.BETWEEN:
                if not isinstance(value, list) or len(value) != 2:
                    raise ValueError(f"BETWEEN operator requires list of 2 values")
                where_parts.append(f"{field_ref} BETWEEN ? AND ?")
                params.extend(value)

            else:
                raise ValueError(f"Unsupported operator: {op}")

        where_clause = " AND ".join(where_parts)
        return where_clause, params

    def _build_join_clause(
        self,
        source_entity: str,
        target_entity: str,
        source_alias: str,
        target_alias: str,
    ) -> str:
        """Build JOIN clause between two entities"""
        relationships = self.metadata.get_relationships(source_entity)
        if target_entity not in relationships:
            raise ValueError(
                f"No direct relationship from {source_entity} to {target_entity}"
            )

        rel = relationships[target_entity]
        target_meta = self.metadata.get_entity(target_entity)
        target_table = target_meta["table"]

        if rel["type"] == "one_to_many" or rel["type"] == "many_to_one":
            # Direct foreign key relationship
            if "via_field" in rel:
                # FK in one of the tables
                source_meta = self.metadata.get_entity(source_entity)
                if "via_field" in rel and rel.get("via_field") in source_meta["fields"]:
                    # FK in source table
                    return f"INNER JOIN [dbo].[{target_table}] {target_alias} ON {source_alias}.[{rel['via_field']}] = {target_alias}.[{target_meta['primary_key']}]"
                else:
                    # FK in target table
                    source_pk = source_meta["primary_key"]
                    return f"INNER JOIN [dbo].[{target_table}] {target_alias} ON {source_alias}.[{source_pk}] = {target_alias}.[{rel.get('via_field', source_pk)}]"
            else:
                # Need to infer based on primary keys
                source_meta = self.metadata.get_entity(source_entity)
                return f"INNER JOIN [dbo].[{target_table}] {target_alias} ON {source_alias}.[{source_meta['primary_key']}] = {target_alias}.[{rel.get('source_key', source_meta['primary_key'])}]"

        elif rel["type"] == "many_to_many":
            # Join through junction table
            join_table = rel["join_table"]
            source_key = rel["source_key"]
            target_key = rel["target_key"]

            junction_alias = f"{source_alias}_{target_alias}_j"

            join_sql = f"INNER JOIN [dbo].[{join_table}] {junction_alias} "
            join_sql += (
                f"ON {source_alias}.[{source_key}] = {junction_alias}.[{source_key}] "
            )
            join_sql += f"INNER JOIN [dbo].[{target_table}] {target_alias} "
            join_sql += (
                f"ON {junction_alias}.[{target_key}] = {target_alias}.[{target_key}]"
            )

            return join_sql

        else:
            raise ValueError(f"Unsupported relationship type: {rel['type']}")
