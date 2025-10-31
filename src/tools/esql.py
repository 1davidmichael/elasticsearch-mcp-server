from typing import Dict, List, Any, Optional

from fastmcp import FastMCP


class EsqlTools:
    """Tools for executing ES|QL queries."""

    def __init__(self, search_client):
        self.search_client = search_client

    def register_tools(self, mcp: FastMCP):
        @mcp.tool()
        def esql_query(query: str, format: Optional[str] = None) -> List[Dict[str, Any]]:
            """
            Execute an ES|QL (Elasticsearch Query Language) query.

            ES|QL is a query language for Elasticsearch that allows you to filter,
            transform, and analyze data with a pipe-like syntax similar to SQL.

            Requirements:
                - Elasticsearch 8.11 or later
                - Not available for OpenSearch

            Args:
                query: Complete ES|QL query string (e.g., "FROM logs | WHERE status_code >= 400 | STATS count = COUNT(*) BY status_code")
                format: Optional output format (json, csv, tsv, txt, yaml). Defaults to json.

            Returns:
                List of dictionaries where each dict represents a row with column names as keys

            Example queries:
                - "FROM my-index | LIMIT 10"
                - "FROM logs-* | WHERE @timestamp > NOW() - 1 hour | STATS count = COUNT(*) BY host"
                - "FROM products | WHERE price > 100 | SORT price DESC | LIMIT 20"
            """
            return self.search_client.esql_query(query=query, format=format)
