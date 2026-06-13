"""
NetworkX Graph Query Engine

Provides graph-based querying capabilities without exposing NetworkX directly.
Uses the same JSON Query DSL approach as the SQL builder.
"""

import networkx as nx
from typing import Dict, List, Any, Optional, Set, Tuple
from entity_metadata import EntityMetadata
from query_dsl import GraphQuery


class GraphQueryEngine:
    """
    Query engine for NetworkX graph traversal.

    The graph represents GRC entities and their relationships,
    allowing for complex traversal queries that would be difficult
    or inefficient in SQL.
    """

    def __init__(self):
        self.graph = nx.DiGraph()
        self.metadata = EntityMetadata()
        self._initialized = False

    def load_from_database(self, db_connection):
        """
        Load graph from database.

        This method populates the graph from the SQL database,
        creating nodes for each entity and edges for relationships.
        """
        import pyodbc

        self._initialized = False
        self.graph.clear()

        try:
            # Load Services
            cursor = db_connection.cursor()
            cursor.execute(
                "SELECT service_id, service_name, description, owner, criticality FROM [dbo].[Service]"
            )
            for row in cursor.fetchall():
                self.graph.add_node(
                    row.service_id,
                    type="Service",
                    name=row.service_name,
                    description=row.description or "",
                    owner=row.owner or "",
                    criticality=row.criticality or "",
                )

            # Load Processes
            cursor.execute(
                "SELECT process_id, process_name, description, service_id, owner FROM [dbo].[Process]"
            )
            for row in cursor.fetchall():
                self.graph.add_node(
                    row.process_id,
                    type="Process",
                    name=row.process_name,
                    description=row.description or "",
                    service_id=row.service_id or "",
                    owner=row.owner or "",
                )

            # Load RAUs
            cursor.execute(
                "SELECT rau_id, rau_name, description, process_id, risk_rating FROM [dbo].[RAU]"
            )
            for row in cursor.fetchall():
                self.graph.add_node(
                    row.rau_id,
                    type="RAU",
                    name=row.rau_name,
                    description=row.description or "",
                    process_id=row.process_id or "",
                    risk_rating=row.risk_rating or "",
                )

            # Load Controls
            cursor.execute(
                "SELECT control_id, control_name, description, control_type, is_automated, frequency FROM [dbo].[Control]"
            )
            for row in cursor.fetchall():
                self.graph.add_node(
                    row.control_id,
                    type="Control",
                    name=row.control_name,
                    description=row.description or "",
                    control_type=row.control_type or "",
                    is_automated=bool(row.is_automated)
                    if row.is_automated is not None
                    else False,
                    frequency=row.frequency or "",
                )

            # Load Risks
            cursor.execute(
                "SELECT risk_id, risk_name, description, category, inherent_risk, residual_risk FROM [dbo].[Risk]"
            )
            for row in cursor.fetchall():
                self.graph.add_node(
                    row.risk_id,
                    type="Risk",
                    name=row.risk_name,
                    description=row.description or "",
                    category=row.category or "",
                    inherent_risk=row.inherent_risk or "",
                    residual_risk=row.residual_risk or "",
                )

            # Load MCRs
            cursor.execute(
                "SELECT mcr_id, mcr_name, requirement, description FROM [dbo].[MCR]"
            )
            for row in cursor.fetchall():
                self.graph.add_node(
                    row.mcr_id,
                    type="MCR",
                    name=row.mcr_name,
                    requirement=row.requirement or "",
                    description=row.description or "",
                )

            # Load Regulations
            cursor.execute(
                "SELECT regulation_id, regulation_name, description, authority FROM [dbo].[Regulation]"
            )
            for row in cursor.fetchall():
                reg_id = f"REG-{row.regulation_id}"
                self.graph.add_node(
                    reg_id,
                    type="Regulation",
                    regulation_id=row.regulation_id,
                    name=row.regulation_name,
                    description=row.description or "",
                    authority=row.authority or "",
                )

            # Now add edges based on relationships

            # Service -> Process (via Process_Service)
            cursor.execute("SELECT service_id, process_id FROM [dbo].[Process_Service]")
            for row in cursor.fetchall():
                if self.graph.has_node(row.service_id) and self.graph.has_node(
                    row.process_id
                ):
                    self.graph.add_edge(
                        row.service_id, row.process_id, relation="has_process"
                    )
                    self.graph.add_edge(
                        row.process_id, row.service_id, relation="belongs_to_service"
                    )

            # Process -> RAU (via process_id in RAU)
            cursor.execute(
                "SELECT DISTINCT process_id, rau_id FROM [dbo].[RAU] WHERE process_id IS NOT NULL"
            )
            for row in cursor.fetchall():
                if self.graph.has_node(row.process_id) and self.graph.has_node(
                    row.rau_id
                ):
                    self.graph.add_edge(row.process_id, row.rau_id, relation="has_rau")
                    self.graph.add_edge(
                        row.rau_id, row.process_id, relation="belongs_to_process"
                    )

            # RAU -> Control (via RAU_Control)
            cursor.execute("SELECT rau_id, control_id FROM [dbo].[RAU_Control]")
            for row in cursor.fetchall():
                if self.graph.has_node(row.rau_id) and self.graph.has_node(
                    row.control_id
                ):
                    self.graph.add_edge(
                        row.rau_id, row.control_id, relation="has_control"
                    )
                    self.graph.add_edge(row.control_id, row.rau_id, relation="controls")

            # RAU -> Risk (via RAU_Risk)
            cursor.execute("SELECT rau_id, risk_id FROM [dbo].[RAU_Risk]")
            for row in cursor.fetchall():
                if self.graph.has_node(row.rau_id) and self.graph.has_node(row.risk_id):
                    self.graph.add_edge(row.rau_id, row.risk_id, relation="has_risk")
                    self.graph.add_edge(row.risk_id, row.rau_id, relation="exists_in")

            # Control -> Risk (via Control_Risk)
            cursor.execute("SELECT control_id, risk_id FROM [dbo].[Control_Risk]")
            for row in cursor.fetchall():
                if self.graph.has_node(row.control_id) and self.graph.has_node(
                    row.risk_id
                ):
                    self.graph.add_edge(
                        row.control_id, row.risk_id, relation="mitigates"
                    )
                    self.graph.add_edge(
                        row.risk_id, row.control_id, relation="mitigated_by"
                    )

            # Control -> MCR (via Control_MCR)
            cursor.execute("SELECT control_id, mcr_id FROM [dbo].[Control_MCR]")
            for row in cursor.fetchall():
                if self.graph.has_node(row.control_id) and self.graph.has_node(
                    row.mcr_id
                ):
                    self.graph.add_edge(
                        row.control_id, row.mcr_id, relation="implements"
                    )
                    self.graph.add_edge(
                        row.mcr_id, row.control_id, relation="implemented_by"
                    )

            # MCR -> Regulation (via MCR_Regulation)
            cursor.execute("SELECT mcr_id, regulation_id FROM [dbo].[MCR_Regulation]")
            for row in cursor.fetchall():
                reg_id = f"REG-{row.regulation_id}"
                if self.graph.has_node(row.mcr_id) and self.graph.has_node(reg_id):
                    self.graph.add_edge(reg_id, row.mcr_id, relation="defines")
                    self.graph.add_edge(row.mcr_id, reg_id, relation="defined_by")

            self._initialized = True

            return {
                "nodes": self.graph.number_of_nodes(),
                "edges": self.graph.number_of_edges(),
                "status": "loaded",
            }

        except Exception as e:
            return {"nodes": 0, "edges": 0, "status": "error", "error": str(e)}

    def execute_query(self, query: GraphQuery) -> Dict[str, Any]:
        """
        Execute a graph query.

        Args:
            query: GraphQuery specification

        Returns:
            Query results with nodes and optional paths
        """
        if not self._initialized:
            return {
                "success": False,
                "error": "Graph not initialized. Call load_from_database first.",
            }

        try:
            # Find start nodes
            if isinstance(query.start_node, str):
                start_nodes = [query.start_node]
            else:
                start_nodes = query.start_node

            # Validate start nodes exist
            for node in start_nodes:
                if not self.graph.has_node(node):
                    # Try to find by name and type
                    matching = self._find_nodes_by_name(node, query.start_type)
                    if matching:
                        start_nodes = matching
                        break
                    else:
                        return {
                            "success": False,
                            "error": f"Start node not found: {node}",
                        }

            results = []

            # Traverse from each start node
            for start_node in start_nodes:
                if query.end_type:
                    # Find paths to specific type
                    paths = self._find_paths_to_type(
                        start_node, query.end_type, query.max_depth, query.filters
                    )
                    results.extend(paths)
                else:
                    # Find all reachable nodes
                    reachable = self._find_reachable_nodes(
                        start_node, query.max_depth, query.filters
                    )
                    results.extend(reachable)

            # Apply limit
            if query.limit and len(results) > query.limit:
                results = results[: query.limit]

            # Format results
            if query.return_path:
                data = [
                    {
                        "path": result["path"],
                        "nodes": [self._node_to_dict(n) for n in result["path"]],
                    }
                    for result in results
                ]
            else:
                # Return just the end nodes
                seen = set()
                data = []
                for result in results:
                    end_node = result["path"][-1]
                    if end_node not in seen:
                        seen.add(end_node)
                        data.append(self._node_to_dict(end_node))

            return {"success": True, "data": data, "count": len(data)}

        except Exception as e:
            return {"success": False, "error": str(e)}

    def _find_nodes_by_name(self, name: str, node_type: str) -> List[str]:
        """Find nodes by name and type"""
        matching = []
        for node, attrs in self.graph.nodes(data=True):
            if attrs.get("type") == node_type and attrs.get("name") == name:
                matching.append(node)
        return matching

    def _find_paths_to_type(
        self,
        start_node: str,
        target_type: str,
        max_depth: int,
        filters: Dict[str, Dict[str, Any]],
    ) -> List[Dict[str, Any]]:
        """Find all paths from start node to nodes of target type"""
        results = []

        # BFS to find paths
        from collections import deque

        queue = deque([(start_node, [start_node])])
        visited_paths = set()

        while queue:
            current, path = queue.popleft()

            # Check depth
            if len(path) > max_depth:
                continue

            # Get current node attributes
            current_attrs = self.graph.nodes[current]

            # Check if current node matches target type
            if current_attrs.get("type") == target_type:
                # Apply filters
                if self._node_matches_filters(current, target_type, filters):
                    path_key = tuple(path)
                    if path_key not in visited_paths:
                        visited_paths.add(path_key)
                        results.append({"path": path})

            # Continue traversal
            if len(path) < max_depth:
                for neighbor in self.graph.successors(current):
                    if neighbor not in path:  # Avoid cycles
                        queue.append((neighbor, path + [neighbor]))

        return results

    def _find_reachable_nodes(
        self, start_node: str, max_depth: int, filters: Dict[str, Dict[str, Any]]
    ) -> List[Dict[str, Any]]:
        """Find all reachable nodes within max_depth"""
        results = []

        # BFS
        from collections import deque

        queue = deque([(start_node, [start_node], 0)])
        visited = {start_node}

        while queue:
            current, path, depth = queue.popleft()

            if depth > 0:  # Don't include start node
                current_attrs = self.graph.nodes[current]
                node_type = current_attrs.get("type")

                if self._node_matches_filters(current, node_type, filters):
                    results.append({"path": path})

            if depth < max_depth:
                for neighbor in self.graph.successors(current):
                    if neighbor not in visited:
                        visited.add(neighbor)
                        queue.append((neighbor, path + [neighbor], depth + 1))

        return results

    def _node_matches_filters(
        self, node_id: str, node_type: str, filters: Dict[str, Dict[str, Any]]
    ) -> bool:
        """Check if node matches type-specific filters"""
        if node_type not in filters:
            return True

        node_attrs = self.graph.nodes[node_id]
        type_filters = filters[node_type]

        for field, value in type_filters.items():
            if field not in node_attrs:
                return False

            node_value = node_attrs[field]

            # Simple equality check (can be extended for operators)
            if isinstance(value, bool):
                if node_value != value:
                    return False
            elif isinstance(value, str):
                if str(node_value).lower() != value.lower():
                    return False
            else:
                if node_value != value:
                    return False

        return True

    def _node_to_dict(self, node_id: str) -> Dict[str, Any]:
        """Convert node to dictionary"""
        attrs = dict(self.graph.nodes[node_id])
        attrs["id"] = node_id
        return attrs

    def get_statistics(self) -> Dict[str, Any]:
        """Get graph statistics"""
        if not self._initialized:
            return {"initialized": False}

        # Count nodes by type
        type_counts = {}
        for node, attrs in self.graph.nodes(data=True):
            node_type = attrs.get("type", "Unknown")
            type_counts[node_type] = type_counts.get(node_type, 0) + 1

        return {
            "initialized": True,
            "total_nodes": self.graph.number_of_nodes(),
            "total_edges": self.graph.number_of_edges(),
            "nodes_by_type": type_counts,
            "is_directed": self.graph.is_directed(),
        }
