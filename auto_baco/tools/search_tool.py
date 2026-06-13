"""Search tool for finding information in documents and databases."""

from typing import List, Dict, Any
import re


class SearchTool:
    """
    Simple search tool for finding information.

    For MVP, this uses basic text search. In production, this could
    integrate with vector databases, Elasticsearch, etc.
    """

    def search_text(
        self, text: str, query: str, case_sensitive: bool = False
    ) -> List[Dict[str, Any]]:
        """
        Search for query in text and return matches with context.

        Args:
            text: Text to search in
            query: Search query
            case_sensitive: Whether search is case-sensitive

        Returns:
            List of match dictionaries with line number and context
        """
        flags = 0 if case_sensitive else re.IGNORECASE
        pattern = re.compile(re.escape(query), flags)

        results = []
        lines = text.split("\n")

        for line_num, line in enumerate(lines, 1):
            if pattern.search(line):
                # Get context (surrounding lines)
                context_start = max(0, line_num - 2)
                context_end = min(len(lines), line_num + 1)
                context = "\n".join(lines[context_start:context_end])

                results.append(
                    {"line_number": line_num, "line": line.strip(), "context": context}
                )

        return results

    def search_file(
        self, file_path: str, query: str, case_sensitive: bool = False
    ) -> List[Dict[str, Any]]:
        """
        Search for query in a file.

        Args:
            file_path: Path to file
            query: Search query
            case_sensitive: Whether search is case-sensitive

        Returns:
            List of match dictionaries
        """
        try:
            with open(file_path, "r", encoding="utf-8") as f:
                text = f.read()

            results = self.search_text(text, query, case_sensitive)

            # Add file path to each result
            for result in results:
                result["file"] = file_path

            return results

        except Exception as e:
            print(f"Error searching file {file_path}: {e}")
            return []

    def search_dict_list(
        self, data: List[Dict[str, Any]], key: str, value: Any
    ) -> List[Dict[str, Any]]:
        """
        Search for items in a list of dictionaries.

        Args:
            data: List of dictionaries to search
            key: Key to search in
            value: Value to match (supports partial string matching)

        Returns:
            List of matching dictionaries
        """
        results = []

        for item in data:
            if key in item:
                item_value = item[key]

                # String partial match
                if isinstance(value, str) and isinstance(item_value, str):
                    if value.lower() in item_value.lower():
                        results.append(item)
                # Exact match for other types
                elif item_value == value:
                    results.append(item)

        return results

    def filter_by_criteria(
        self, data: List[Dict[str, Any]], criteria: Dict[str, Any]
    ) -> List[Dict[str, Any]]:
        """
        Filter list of dictionaries by multiple criteria.

        Args:
            data: List of dictionaries
            criteria: Dictionary of key-value pairs to match

        Returns:
            List of matching dictionaries
        """
        results = []

        for item in data:
            matches = True

            for key, value in criteria.items():
                if key not in item or item[key] != value:
                    matches = False
                    break

            if matches:
                results.append(item)

        return results
