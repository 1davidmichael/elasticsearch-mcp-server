from typing import Dict, List, Any, Optional

from src.clients.base import SearchClientBase


class EsqlClient(SearchClientBase):
    """Client for executing ES|QL queries."""

    def _check_esql_support(self):
        """
        Check if the Elasticsearch cluster supports ES|QL.

        ES|QL is only available in Elasticsearch 8.11+.

        Raises:
            NotImplementedError: If engine is not Elasticsearch
            RuntimeError: If Elasticsearch version is below 8.11
        """
        # Only Elasticsearch supports ES|QL
        if self.engine_type != "elasticsearch":
            raise NotImplementedError(
                "ES|QL is only supported for Elasticsearch, not OpenSearch"
            )

        # Check Elasticsearch cluster version
        try:
            info = self.client.info()
            version_str = info.get("version", {}).get("number", "0.0.0")
            version_parts = version_str.split(".")

            major = int(version_parts[0])
            minor = int(version_parts[1]) if len(version_parts) > 1 else 0

            # ES|QL requires Elasticsearch 8.11+
            if major < 8 or (major == 8 and minor < 11):
                raise RuntimeError(
                    f"ES|QL requires Elasticsearch 8.11 or later. "
                    f"Current version: {version_str}"
                )

        except Exception as e:
            if isinstance(e, (NotImplementedError, RuntimeError)):
                raise
            self.logger.warning(
                f"Could not verify Elasticsearch version for ES|QL support: {e}"
            )

    def esql_query(
        self, query: str, format: Optional[str] = None
    ) -> List[Dict[str, Any]]:
        """
        Execute an ES|QL query and return results.

        ES|QL (Elasticsearch Query Language) is a query language for Elasticsearch
        that allows you to filter, transform, and analyze data with a pipe-like
        syntax.

        Note: Requires Elasticsearch 8.11 or later.

        Args:
            query: Complete ES|QL query string
            format: Optional output format (json, csv, tsv, txt, yaml).
                   Defaults to json.

        Returns:
            List of dictionaries where each dict represents a row with column
            names as keys

        Raises:
            NotImplementedError: If engine is not Elasticsearch
            RuntimeError: If Elasticsearch version is below 8.11

        Example:
            >>> client.esql_query(
            ...     "FROM logs | WHERE status_code >= 400 | "
            ...     "STATS count = COUNT(*) BY status_code"
            ... )
            [{"status_code": 404, "count": 120}, {"status_code": 500, "count": 45}]
        """
        # Check if ES|QL is supported
        self._check_esql_support()

        # Execute the query using the native ES|QL client
        # Default to json format if not specified
        response = self.client.esql.query(query=query, format=format or "json")

        # Transform the response to a list of objects
        # ES|QL returns data with separate columns and values arrays
        if isinstance(response, dict):
            columns = response.get("columns", [])
            values = response.get("values", [])

            # Extract column names
            column_names = [col.get("name") for col in columns]

            # Transform rows into list of dictionaries
            results = []
            for row in values:
                row_dict = {}
                for i, value in enumerate(row):
                    if i < len(column_names):
                        row_dict[column_names[i]] = value
                results.append(row_dict)

            return results

        # If response is not in expected format, return it as-is
        return response
