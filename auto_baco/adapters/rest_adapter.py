"""REST adapter for external tool APIs."""

from typing import Dict, Any, Optional
import json


class RESTAdapter:
    """
    REST adapter for calling external tool APIs.
    Designed for container deployments where tools are microservices.
    """

    def __init__(self, config):
        """
        Initialize REST adapter.

        Args:
            config: Config instance
        """
        self.config = config
        self.timeout = config.get("tools.timeout", 30)
        self.session = None
        self._initialize_session()

    def _initialize_session(self):
        """Initialize HTTP session with retry logic."""
        try:
            import requests
            from requests.adapters import HTTPAdapter
            from requests.packages.urllib3.util.retry import Retry

            self.session = requests.Session()

            # Configure retries
            retry_strategy = Retry(
                total=3, backoff_factor=0.5, status_forcelist=[429, 500, 502, 503, 504]
            )

            adapter = HTTPAdapter(max_retries=retry_strategy)
            self.session.mount("http://", adapter)
            self.session.mount("https://", adapter)

        except ImportError:
            print("WARNING: requests package not installed. Run: pip install requests")
            self.session = None

    def call_tool(
        self, tool_name: str, endpoint: str, params: Dict[str, Any]
    ) -> Dict[str, Any]:
        """
        Call a tool via REST API.

        Args:
            tool_name: Name of the tool
            endpoint: API endpoint URL
            params: Parameters to send

        Returns:
            Response dictionary
        """
        if not self.session:
            return self._mock_response(tool_name, params)

        try:
            response = self.session.post(
                endpoint,
                json=params,
                timeout=self.timeout,
                headers={"Content-Type": "application/json"},
            )

            response.raise_for_status()
            return response.json()

        except Exception as e:
            print(f"Tool API Error ({tool_name}): {e}")
            return {
                "error": str(e),
                "tool": tool_name,
                "mock": True,
                "data": self._mock_response(tool_name, params),
            }

    def sql_query(self, query: str, database: Optional[str] = None) -> Dict[str, Any]:
        """
        Execute SQL query via REST API.

        Args:
            query: SQL query string
            database: Optional database name

        Returns:
            Query results
        """
        endpoint = f"{self.config.get('tools.sql_api')}/query"
        params = {"query": query, "database": database}

        return self.call_tool("sql", endpoint, params)

    def jira_search(self, jql: str, fields: Optional[list] = None) -> Dict[str, Any]:
        """
        Search Jira issues via REST API.

        Args:
            jql: JQL query string
            fields: Optional list of fields to return

        Returns:
            Search results
        """
        endpoint = f"{self.config.get('tools.jira_api')}/search"
        params = {"jql": jql, "fields": fields or ["key", "summary", "status"]}

        return self.call_tool("jira", endpoint, params)

    def sharepoint_search(
        self, query: str, site: Optional[str] = None
    ) -> Dict[str, Any]:
        """
        Search SharePoint documents via REST API.

        Args:
            query: Search query
            site: Optional site name

        Returns:
            Search results
        """
        endpoint = f"{self.config.get('tools.sharepoint_api')}/search"
        params = {"query": query, "site": site}

        return self.call_tool("sharepoint", endpoint, params)

    def confluence_search(
        self, query: str, space: Optional[str] = None
    ) -> Dict[str, Any]:
        """
        Search Confluence pages via REST API.

        Args:
            query: Search query
            space: Optional space key

        Returns:
            Search results
        """
        endpoint = f"{self.config.get('tools.confluence_api')}/search"
        params = {"query": query, "space": space}

        return self.call_tool("confluence", endpoint, params)

    def query_grc_data(self, query_spec: Dict[str, Any]) -> Dict[str, Any]:
        """
        Query GRC data using semantic query DSL.

        This method uses the Query API semantic layer instead of
        raw SQL generation. The LLM generates JSON queries that are
        compiled to safe, parameterized SQL server-side.

        Args:
            query_spec: Query specification with query_type and query
                Examples:
                    {"query_type": "entity", "query": {"entity": "Control", ...}}
                    {"query_type": "related", "query": {"source_entity": "Service", ...}}
                    {"query_type": "graph", "query": {"start_node": "Wire Transfer", ...}}

        Returns:
            Query results with data array and metadata

        Example:
            # Find all automated controls
            result = rest_adapter.query_grc_data({
                "query_type": "entity",
                "query": {
                    "entity": "Control",
                    "filters": [
                        {"field": "is_automated", "operator": "equals", "value": true}
                    ],
                    "limit": 20
                }
            })
        """
        endpoint = f"{self.config.get('tools.query_api')}/api/query"
        return self.call_tool("query_api", endpoint, query_spec)

    def query_grc_entity(
        self,
        entity: str,
        filters: Optional[Dict[str, Any]] = None,
        fields: Optional[list] = None,
        limit: int = 50,
    ) -> Dict[str, Any]:
        """
        Simplified GRC entity query.

        Args:
            entity: Entity name (e.g., "Control", "RAU", "Service")
            filters: Simple field=value filter dict
            fields: List of fields to return (None = all)
            limit: Maximum results

        Returns:
            Query results

        Example:
            # Find preventive controls
            result = rest_adapter.query_grc_entity(
                "Control",
                filters={"control_type": "preventive"},
                limit=10
            )
        """
        # Build filter conditions
        filter_conditions = []
        if filters:
            for field, value in filters.items():
                filter_conditions.append(
                    {"field": field, "operator": "equals", "value": value}
                )

        query_spec = {
            "query_type": "entity",
            "query": {
                "entity": entity,
                "filters": filter_conditions,
                "fields": fields,
                "limit": limit,
            },
        }

        return self.query_grc_data(query_spec)

    def query_grc_related(
        self,
        source_entity: str,
        target_entity: str,
        source_name: Optional[str] = None,
        target_filters: Optional[Dict[str, Any]] = None,
        limit: int = 50,
    ) -> Dict[str, Any]:
        """
        Query for related GRC entities across relationships.

        Args:
            source_entity: Starting entity type (e.g., "Service")
            target_entity: Target entity type (e.g., "Control")
            source_name: Name of source entity instance
            target_filters: Filters on target entity
            limit: Maximum results

        Returns:
            Query results

        Example:
            # Find controls for Wire Transfer service
            result = rest_adapter.query_grc_related(
                "Service",
                "Control",
                source_name="Wire Transfer"
            )
        """
        source_filters = []
        if source_name:
            # Use common name field patterns
            name_fields = ["name", f"{source_entity.lower()}_name"]
            # Try first likely field - API will validate
            source_filters.append(
                {
                    "field": name_fields[1]
                    if len(source_entity) > 3
                    else name_fields[0],
                    "operator": "equals",
                    "value": source_name,
                }
            )

        target_filter_conditions = []
        if target_filters:
            for field, value in target_filters.items():
                target_filter_conditions.append(
                    {"field": field, "operator": "equals", "value": value}
                )

        query_spec = {
            "query_type": "related",
            "query": {
                "source_entity": source_entity,
                "source_filters": source_filters,
                "target_entity": target_entity,
                "target_filters": target_filter_conditions,
                "limit": limit,
            },
        }

        return self.query_grc_data(query_spec)

    def query_grc_graph(
        self,
        start_node: str,
        start_type: str,
        end_type: Optional[str] = None,
        max_depth: int = 3,
        filters: Optional[Dict[str, Dict[str, Any]]] = None,
        limit: int = 50,
    ) -> Dict[str, Any]:
        """
        Execute graph traversal query on GRC knowledge graph.

        Args:
            start_node: Starting node name or ID
            start_type: Type of starting node
            end_type: Target node type (None = all reachable)
            max_depth: Maximum traversal depth
            filters: Filters by node type
            limit: Maximum results

        Returns:
            Query results with nodes or paths

        Example:
            # Find all controls reachable from Wire Transfer service
            result = rest_adapter.query_grc_graph(
                start_node="Wire Transfer",
                start_type="Service",
                end_type="Control",
                max_depth=4
            )
        """
        query_spec = {
            "query_type": "graph",
            "query": {
                "start_node": start_node,
                "start_type": start_type,
                "end_type": end_type,
                "max_depth": max_depth,
                "filters": filters or {},
                "return_path": False,
                "limit": limit,
            },
        }

        return self.query_grc_data(query_spec)

    def _mock_response(self, tool_name: str, params: Dict[str, Any]) -> Dict[str, Any]:
        """
        Return mock response when API not available.

        Args:
            tool_name: Tool name
            params: Request parameters

        Returns:
            Mock response
        """
        if tool_name == "sql":
            return {
                "rows": [
                    {
                        "id": "RAU-001",
                        "name": "Wire Transfer Processing",
                        "risk_level": "high",
                    },
                    {
                        "id": "RAU-002",
                        "name": "Journal Entry Authorization",
                        "risk_level": "medium",
                    },
                ],
                "count": 2,
            }

        elif tool_name == "jira":
            return {
                "issues": [
                    {
                        "key": "AUDIT-123",
                        "summary": "Wire transfer control review",
                        "status": "Open",
                    },
                    {
                        "key": "AUDIT-124",
                        "summary": "Journal entry testing",
                        "status": "In Progress",
                    },
                ],
                "total": 2,
            }

        elif tool_name == "sharepoint":
            return {
                "documents": [
                    {
                        "title": "Wire Transfer Policy",
                        "url": "/policies/wire-transfer.pdf",
                    },
                    {"title": "SOX 404 Controls", "url": "/compliance/sox-404.docx"},
                ],
                "total": 2,
            }

        elif tool_name == "confluence":
            return {
                "pages": [
                    {
                        "title": "Wire Transfer Process",
                        "url": "/wiki/wire-transfer-process",
                    },
                    {"title": "Control Matrix", "url": "/wiki/control-matrix"},
                ],
                "total": 2,
            }

        elif tool_name == "query_api":
            # Mock response for GRC Query API
            query_type = params.get("query_type", "entity")

            if query_type == "entity":
                entity = params.get("query", {}).get("entity", "Unknown")
                return {
                    "success": True,
                    "data": [
                        {
                            "id": f"{entity}-001",
                            "name": f"Mock {entity} 1",
                            "description": f"Mock {entity} description",
                        },
                        {
                            "id": f"{entity}-002",
                            "name": f"Mock {entity} 2",
                            "description": f"Mock {entity} description",
                        },
                    ],
                    "count": 2,
                }

            elif query_type == "related":
                target = params.get("query", {}).get("target_entity", "Unknown")
                return {
                    "success": True,
                    "data": [
                        {
                            "id": f"{target}-001",
                            "name": f"Mock Related {target}",
                            "description": f"Mock related entity",
                        }
                    ],
                    "count": 1,
                }

            elif query_type == "graph":
                return {
                    "success": True,
                    "data": [
                        {"id": "NODE-001", "type": "Control", "name": "Mock Control 1"},
                        {"id": "NODE-002", "type": "Control", "name": "Mock Control 2"},
                    ],
                    "count": 2,
                }

            return {"success": True, "data": [], "count": 0}

        return {"mock": True, "tool": tool_name, "params": params}

    def is_available(self) -> bool:
        """Check if REST adapter is available."""
        return self.session is not None
